"""
Tour generation service.
"""

import os
import uuid
from datetime import datetime
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from backend.config import get_settings
from backend.models.property import Property, PropertyImage
from backend.models.tour import Tour, TourSegment, TourStatus
from backend.schemas.tour import TourCreate, TourUpdate, TourGenerateRequest
from backend.engines.spatial_intelligence import SpatialIntelligenceEngine
from backend.engines.feature_identification import FeatureIdentificationEngine
from backend.engines.tour_planning import TourPlanningEngine
from backend.engines.video_generation import VideoGenerationEngine, VideoConfig
from backend.engines.audio_system import AudioSystemEngine
from backend.engines.style_customization import StyleCustomizationEngine, StylePreset

settings = get_settings()


class TourService:
    """Service for tour generation and management."""

    def __init__(self):
        self.spatial_engine = SpatialIntelligenceEngine()
        self.feature_engine = FeatureIdentificationEngine()
        self.tour_planner = TourPlanningEngine()
        self.video_engine = VideoGenerationEngine()
        self.audio_engine = AudioSystemEngine()
        self.style_engine = StyleCustomizationEngine()

    async def create_tour(
        self, db: AsyncSession, tour_data: TourCreate, creator_id: int
    ) -> Tour:
        """Create a new tour record."""
        tour = Tour(
            creator_id=creator_id,
            **tour_data.model_dump()
        )
        db.add(tour)
        await db.commit()
        await db.refresh(tour)
        return tour

    async def get_tour(self, db: AsyncSession, tour_id: int) -> Optional[Tour]:
        """Get tour by ID with segments."""
        result = await db.execute(
            select(Tour)
            .options(selectinload(Tour.segments))
            .where(Tour.id == tour_id)
        )
        return result.scalar_one_or_none()

    async def get_tours(
        self,
        db: AsyncSession,
        creator_id: int,
        skip: int = 0,
        limit: int = 20,
    ) -> Tuple[List[Tour], int]:
        """Get paginated list of tours for a creator."""
        count_result = await db.execute(
            select(func.count(Tour.id)).where(Tour.creator_id == creator_id)
        )
        total = count_result.scalar()

        result = await db.execute(
            select(Tour)
            .where(Tour.creator_id == creator_id)
            .order_by(Tour.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        tours = result.scalars().all()

        return tours, total

    async def update_tour(
        self, db: AsyncSession, tour_id: int, tour_data: TourUpdate
    ) -> Optional[Tour]:
        """Update a tour."""
        tour = await self.get_tour(db, tour_id)
        if not tour:
            return None

        update_data = tour_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(tour, field, value)

        await db.commit()
        await db.refresh(tour)
        return tour

    async def delete_tour(self, db: AsyncSession, tour_id: int) -> bool:
        """Delete a tour."""
        tour = await self.get_tour(db, tour_id)
        if not tour:
            return False

        # Delete video file if exists
        if tour.video_path and os.path.exists(tour.video_path):
            os.remove(tour.video_path)

        await db.delete(tour)
        await db.commit()
        return True

    async def generate_tour(
        self,
        db: AsyncSession,
        request: TourGenerateRequest,
        creator_id: int,
    ) -> Tour:
        """Generate a complete virtual tour."""
        # Get property with images
        result = await db.execute(
            select(Property)
            .options(selectinload(Property.images))
            .where(Property.id == request.property_id)
        )
        property_obj = result.scalar_one_or_none()

        if not property_obj:
            raise ValueError(f"Property {request.property_id} not found")

        # Filter images if specific ones requested
        if request.image_ids:
            images = [img for img in property_obj.images if img.id in request.image_ids]
        else:
            images = list(property_obj.images)

        if not images:
            raise ValueError("No images available for tour")

        # Create tour record
        tour = Tour(
            property_id=property_obj.id,
            creator_id=creator_id,
            title=request.title or f"Tour of {property_obj.title}",
            style_type=request.style_type,
            status=TourStatus.PROCESSING,
            include_branding=request.include_branding,
            feature_emphasis=request.feature_emphasis,
            processing_started_at=datetime.utcnow(),
        )
        db.add(tour)
        await db.commit()
        await db.refresh(tour)

        try:
            # Analyze images
            spatial_analyses = []
            feature_analyses = []
            image_data = []

            for image in images:
                spatial = await self.spatial_engine.analyze_image(image.file_path)
                features = await self.feature_engine.analyze_image(image.file_path)

                spatial_analyses.append(spatial)
                feature_analyses.append(features)
                image_data.append({
                    "id": image.id,
                    "path": image.file_path,
                    "room_type": spatial.room_type.value,
                })

            # Get style
            style_preset = StylePreset(request.style_type)
            style = self.style_engine.get_preset_style(style_preset)

            if request.custom_style:
                style = self.style_engine.create_custom_style(
                    "custom", style_preset, request.custom_style
                )

            # Create tour plan
            property_info = {
                "title": property_obj.title,
                "address": property_obj.address,
                "city": property_obj.city,
                "price": property_obj.price,
                "bedrooms": property_obj.bedrooms,
                "bathrooms": property_obj.bathrooms,
                "property_type": property_obj.property_type.value,
            }

            tour_plan = await self.tour_planner.create_tour_plan(
                images=image_data,
                spatial_analyses=spatial_analyses,
                feature_analyses=feature_analyses,
                property_info=property_info,
                user_preferences={
                    "style": request.style_type,
                    "feature_emphasis": request.feature_emphasis,
                },
            )

            # Adjust duration if specified
            if request.target_duration:
                tour_plan = self.tour_planner.adjust_plan_for_duration(
                    tour_plan, request.target_duration
                )

            # Generate audio
            audio_path = None
            if request.include_audio:
                room_types = [s.room_type for s in spatial_analyses]
                audio_profile = await self.audio_engine.create_audio_profile(
                    room_types=room_types,
                    property_style=request.style_type,
                    duration=tour_plan.total_duration,
                )

                audio_path = os.path.join(
                    settings.output_dir, f"audio_{tour.id}.mp3"
                )
                await self.audio_engine.generate_background_audio(
                    audio_profile, audio_path
                )

            # Generate video
            output_dir = os.path.join(settings.output_dir, str(tour.id))
            os.makedirs(output_dir, exist_ok=True)

            video_path = os.path.join(output_dir, f"tour_{tour.id}.mp4")
            image_paths = {img.id: img.file_path for img in images}

            # Get branding if requested
            branding = None
            if request.include_branding:
                result = await db.execute(
                    select(Property)
                    .options(selectinload(Property.owner))
                    .where(Property.id == property_obj.id)
                )
                prop_with_owner = result.scalar_one()
                owner = prop_with_owner.owner

                branding = {
                    "include_intro": True,
                    "include_outro": True,
                    "brand_color": owner.brand_color if owner else "#2563eb",
                    "logo_path": owner.logo_url if owner else None,
                }

            await self.video_engine.generate_tour_video(
                tour_plan=tour_plan,
                image_paths=image_paths,
                output_path=video_path,
                audio_path=audio_path,
                branding=branding,
            )

            # Generate thumbnail
            primary_image = next(
                (img for img in images if img.is_primary),
                images[0]
            )
            thumbnail_path = os.path.join(output_dir, f"thumb_{tour.id}.jpg")
            self.video_engine.generate_thumbnail(
                primary_image.file_path, thumbnail_path
            )

            # Create tour segments
            for segment_plan in tour_plan.segments:
                segment = TourSegment(
                    tour_id=tour.id,
                    image_id=segment_plan.image_id,
                    order=segment_plan.order,
                    duration=segment_plan.duration,
                    start_zoom=segment_plan.camera_movement.get("start_zoom", 1.0),
                    end_zoom=segment_plan.camera_movement.get("end_zoom", 1.1),
                    pan_x=segment_plan.camera_movement.get("pan_x", 0),
                    pan_y=segment_plan.camera_movement.get("pan_y", 0),
                    transition_type=segment_plan.transition_to_next.get("type", "crossfade"),
                    transition_duration=segment_plan.transition_to_next.get("duration", 1.0),
                )
                db.add(segment)

            # Update tour record
            tour.status = TourStatus.COMPLETED
            tour.video_path = video_path
            tour.thumbnail_path = thumbnail_path
            tour.duration = tour_plan.total_duration
            tour.tour_path = [s.image_id for s in tour_plan.segments]
            tour.processing_completed_at = datetime.utcnow()

            await db.commit()
            await db.refresh(tour)

            return tour

        except Exception as e:
            # Update tour with error
            tour.status = TourStatus.FAILED
            tour.error_message = str(e)
            await db.commit()
            raise

    async def analyze_for_tour(
        self, db: AsyncSession, property_id: int
    ) -> Dict[str, Any]:
        """Analyze property images and return tour recommendations."""
        result = await db.execute(
            select(Property)
            .options(selectinload(Property.images))
            .where(Property.id == property_id)
        )
        property_obj = result.scalar_one_or_none()

        if not property_obj:
            raise ValueError(f"Property {property_id} not found")

        images = list(property_obj.images)
        if not images:
            raise ValueError("No images available")

        # Analyze all images
        spatial_analyses = []
        feature_analyses = []
        image_data = []

        for image in images:
            spatial = await self.spatial_engine.analyze_image(image.file_path)
            features = await self.feature_engine.analyze_image(image.file_path)

            spatial_analyses.append({
                "image_id": image.id,
                "room_type": spatial.room_type.value,
                "confidence": spatial.confidence,
                "lighting": spatial.lighting_analysis,
            })
            feature_analyses.append({
                "image_id": image.id,
                "features": [f.name for f in features.features],
                "quality_score": features.room_score,
                "recommendations": features.highlight_recommendations,
            })
            image_data.append({
                "id": image.id,
                "path": image.file_path,
            })

        # Get style recommendation
        all_features = []
        for fa in feature_analyses:
            all_features.extend(fa["features"])

        property_info = {
            "price": property_obj.price,
            "property_type": property_obj.property_type.value,
        }
        recommended_style = self.style_engine.recommend_style(
            property_info, all_features
        )

        # Calculate suggested path
        ordered_ids = [img.id for img in sorted(images, key=lambda x: x.order)]

        # Estimate duration
        estimated_duration = len(images) * 5.0 + len(images) * 1.0  # segments + transitions

        return {
            "spatial_analysis": spatial_analyses,
            "feature_analysis": feature_analyses,
            "recommendations": {
                "style": recommended_style.value,
                "features_to_highlight": list(set(all_features))[:10],
            },
            "suggested_path": ordered_ids,
            "estimated_duration": estimated_duration,
        }

    async def generate_preview(
        self, db: AsyncSession, tour_id: int, max_duration: float = 30.0
    ) -> str:
        """Generate a short preview of a tour."""
        tour = await self.get_tour(db, tour_id)
        if not tour:
            raise ValueError(f"Tour {tour_id} not found")

        if not tour.video_path or not os.path.exists(tour.video_path):
            raise ValueError("Tour video not found")

        # Generate preview path
        preview_path = tour.video_path.replace(".mp4", "_preview.mp4")

        # Create preview using video engine
        # This would trim the existing video or regenerate a shorter version

        return preview_path

    async def increment_view_count(self, db: AsyncSession, tour_id: int):
        """Increment the view count for a tour."""
        tour = await self.get_tour(db, tour_id)
        if tour:
            tour.view_count += 1
            await db.commit()

    async def get_tour_stats(self, db: AsyncSession, creator_id: int) -> Dict[str, Any]:
        """Get tour statistics for a creator."""
        result = await db.execute(
            select(Tour).where(Tour.creator_id == creator_id)
        )
        tours = result.scalars().all()

        total_views = sum(t.view_count for t in tours)
        total_shares = sum(t.share_count for t in tours)
        completed = sum(1 for t in tours if t.status == TourStatus.COMPLETED)

        return {
            "total_tours": len(tours),
            "completed_tours": completed,
            "total_views": total_views,
            "total_shares": total_shares,
            "average_views": total_views / len(tours) if tours else 0,
        }
