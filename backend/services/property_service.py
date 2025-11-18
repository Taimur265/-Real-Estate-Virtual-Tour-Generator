"""
Property management service.
"""

import os
import uuid
from typing import List, Optional, Tuple
from PIL import Image
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from backend.config import get_settings
from backend.models.property import Property, PropertyImage
from backend.schemas.property import PropertyCreate, PropertyUpdate
from backend.engines.spatial_intelligence import SpatialIntelligenceEngine
from backend.engines.feature_identification import FeatureIdentificationEngine

settings = get_settings()


class PropertyService:
    """Service for property management operations."""

    def __init__(self):
        self.spatial_engine = SpatialIntelligenceEngine()
        self.feature_engine = FeatureIdentificationEngine()

    async def create_property(
        self, db: AsyncSession, property_data: PropertyCreate, owner_id: int
    ) -> Property:
        """Create a new property."""
        property_obj = Property(
            owner_id=owner_id,
            **property_data.model_dump()
        )
        db.add(property_obj)
        await db.commit()
        await db.refresh(property_obj)
        return property_obj

    async def get_property(
        self, db: AsyncSession, property_id: int
    ) -> Optional[Property]:
        """Get property by ID with images."""
        result = await db.execute(
            select(Property)
            .options(selectinload(Property.images))
            .where(Property.id == property_id)
        )
        return result.scalar_one_or_none()

    async def get_properties(
        self,
        db: AsyncSession,
        owner_id: int,
        skip: int = 0,
        limit: int = 20,
    ) -> Tuple[List[Property], int]:
        """Get paginated list of properties for an owner."""
        # Get total count
        count_result = await db.execute(
            select(func.count(Property.id)).where(Property.owner_id == owner_id)
        )
        total = count_result.scalar()

        # Get properties
        result = await db.execute(
            select(Property)
            .options(selectinload(Property.images))
            .where(Property.owner_id == owner_id)
            .order_by(Property.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        properties = result.scalars().all()

        return properties, total

    async def update_property(
        self, db: AsyncSession, property_id: int, property_data: PropertyUpdate
    ) -> Optional[Property]:
        """Update a property."""
        property_obj = await self.get_property(db, property_id)
        if not property_obj:
            return None

        update_data = property_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(property_obj, field, value)

        await db.commit()
        await db.refresh(property_obj)
        return property_obj

    async def delete_property(self, db: AsyncSession, property_id: int) -> bool:
        """Delete a property."""
        property_obj = await self.get_property(db, property_id)
        if not property_obj:
            return False

        await db.delete(property_obj)
        await db.commit()
        return True

    async def add_image(
        self,
        db: AsyncSession,
        property_id: int,
        file_content: bytes,
        filename: str,
        room_type: Optional[str] = None,
        analyze: bool = True,
    ) -> PropertyImage:
        """Add an image to a property."""
        # Generate unique filename
        ext = os.path.splitext(filename)[1]
        unique_filename = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(settings.upload_dir, str(property_id), unique_filename)

        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)

        # Get image dimensions
        with Image.open(file_path) as img:
            width, height = img.size

        # Create thumbnail
        thumbnail_path = await self._create_thumbnail(file_path, property_id)

        # Create database record
        image = PropertyImage(
            property_id=property_id,
            filename=unique_filename,
            file_path=file_path,
            thumbnail_path=thumbnail_path,
            room_type=room_type,
            width=width,
            height=height,
        )

        # Analyze image if requested
        if analyze:
            try:
                spatial_analysis = await self.spatial_engine.analyze_image(file_path)
                feature_analysis = await self.feature_engine.analyze_image(file_path)

                image.room_type = spatial_analysis.room_type.value
                image.spatial_data = {
                    "dimensions": spatial_analysis.dimensions_estimate,
                    "focal_points": spatial_analysis.focal_points[:5],
                    "lighting": spatial_analysis.lighting_analysis,
                    "perspective": spatial_analysis.perspective_info,
                    "colors": [list(c) for c in spatial_analysis.color_palette],
                }
                image.detected_features = {
                    "features": [
                        {
                            "name": f.name,
                            "category": f.category.value,
                            "confidence": f.confidence,
                            "quality_score": f.quality_score,
                        }
                        for f in feature_analysis.features
                    ],
                    "quality": feature_analysis.quality_indicators,
                    "room_score": feature_analysis.room_score,
                }
                image.quality_score = feature_analysis.room_score
            except Exception as e:
                # Log error but continue
                import logging
                logging.error(f"Image analysis failed: {e}")

        db.add(image)
        await db.commit()
        await db.refresh(image)

        return image

    async def _create_thumbnail(
        self, image_path: str, property_id: int, size: Tuple[int, int] = (400, 300)
    ) -> str:
        """Create a thumbnail for an image."""
        thumbnail_dir = os.path.join(settings.upload_dir, str(property_id), "thumbnails")
        os.makedirs(thumbnail_dir, exist_ok=True)

        filename = os.path.basename(image_path)
        thumbnail_path = os.path.join(thumbnail_dir, f"thumb_{filename}")

        with Image.open(image_path) as img:
            img.thumbnail(size, Image.Resampling.LANCZOS)
            img.save(thumbnail_path)

        return thumbnail_path

    async def delete_image(
        self, db: AsyncSession, image_id: int
    ) -> bool:
        """Delete a property image."""
        result = await db.execute(
            select(PropertyImage).where(PropertyImage.id == image_id)
        )
        image = result.scalar_one_or_none()

        if not image:
            return False

        # Delete files
        if os.path.exists(image.file_path):
            os.remove(image.file_path)
        if image.thumbnail_path and os.path.exists(image.thumbnail_path):
            os.remove(image.thumbnail_path)

        await db.delete(image)
        await db.commit()
        return True

    async def reorder_images(
        self, db: AsyncSession, property_id: int, image_order: List[int]
    ) -> bool:
        """Reorder property images."""
        result = await db.execute(
            select(PropertyImage).where(PropertyImage.property_id == property_id)
        )
        images = {img.id: img for img in result.scalars().all()}

        for order, image_id in enumerate(image_order):
            if image_id in images:
                images[image_id].order = order

        await db.commit()
        return True

    async def set_primary_image(
        self, db: AsyncSession, property_id: int, image_id: int
    ) -> bool:
        """Set the primary image for a property."""
        # Reset all images
        result = await db.execute(
            select(PropertyImage).where(PropertyImage.property_id == property_id)
        )
        for image in result.scalars().all():
            image.is_primary = (image.id == image_id)

        await db.commit()
        return True

    async def analyze_property(
        self, db: AsyncSession, property_id: int
    ) -> dict:
        """Run full analysis on all property images."""
        property_obj = await self.get_property(db, property_id)
        if not property_obj:
            return {}

        results = {
            "spatial_analyses": [],
            "feature_analyses": [],
            "overall_score": 0,
            "recommendations": [],
        }

        total_score = 0
        for image in property_obj.images:
            try:
                spatial = await self.spatial_engine.analyze_image(image.file_path)
                features = await self.feature_engine.analyze_image(image.file_path)

                results["spatial_analyses"].append({
                    "image_id": image.id,
                    "room_type": spatial.room_type.value,
                    "confidence": spatial.confidence,
                })
                results["feature_analyses"].append({
                    "image_id": image.id,
                    "features": [f.name for f in features.features],
                    "score": features.room_score,
                })

                total_score += features.room_score

                # Update image with analysis
                image.quality_score = features.room_score
                image.room_type = spatial.room_type.value
            except Exception:
                continue

        if property_obj.images:
            results["overall_score"] = total_score / len(property_obj.images)

        await db.commit()
        return results
