"""
MLS (Multiple Listing Service) integration service.
"""

import httpx
from typing import Dict, List, Optional, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.config import get_settings
from backend.models.integration import MLSListing, MLSProvider
from backend.models.property import Property
from backend.services.property_service import PropertyService

settings = get_settings()


class MLSService:
    """Service for integrating with MLS systems."""

    def __init__(self):
        self.property_service = PropertyService()

    async def import_from_mls(
        self,
        db: AsyncSession,
        mls_number: str,
        provider: MLSProvider,
        user_id: int,
    ) -> Property:
        """
        Import a property listing from an MLS system.

        Args:
            db: Database session
            mls_number: MLS listing number
            provider: MLS provider to query
            user_id: User importing the listing

        Returns:
            Created Property object
        """
        # Fetch listing data from MLS
        listing_data = await self._fetch_mls_listing(mls_number, provider)

        # Create MLS listing record
        mls_listing = MLSListing(
            user_id=user_id,
            mls_number=mls_number,
            mls_provider=provider,
            raw_data=listing_data,
            image_urls=listing_data.get("images", []),
        )
        db.add(mls_listing)

        # Convert to property
        property_data = self._convert_to_property(listing_data)
        from backend.schemas.property import PropertyCreate
        property_create = PropertyCreate(**property_data)

        property_obj = await self.property_service.create_property(
            db, property_create, user_id
        )

        # Link MLS listing to property
        mls_listing.property_id = property_obj.id
        mls_listing.is_imported = True

        # Download and attach images
        await self._import_images(db, property_obj.id, listing_data.get("images", []))

        await db.commit()

        return property_obj

    async def _fetch_mls_listing(
        self, mls_number: str, provider: MLSProvider
    ) -> Dict[str, Any]:
        """
        Fetch listing data from MLS API.

        Note: In production, this would connect to actual MLS APIs.
        """
        # Provider-specific API endpoints
        endpoints = {
            MLSProvider.GENERIC: "https://api.example-mls.com/listings",
            MLSProvider.CRMLS: "https://api.crmls.com/v1/listings",
            MLSProvider.BRIGHT_MLS: "https://api.brightmls.com/listings",
        }

        # For demo purposes, return mock data
        # In production, make actual API calls
        return {
            "mls_number": mls_number,
            "address": "123 Main Street",
            "city": "Los Angeles",
            "state": "CA",
            "zip_code": "90001",
            "price": 750000,
            "bedrooms": 3,
            "bathrooms": 2,
            "square_feet": 1800,
            "year_built": 2010,
            "description": "Beautiful home with modern amenities",
            "property_type": "residential",
            "images": [],
            "features": ["hardwood floors", "granite countertops"],
        }

    def _convert_to_property(self, listing_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert MLS listing data to property format."""
        return {
            "title": f"{listing_data.get('bedrooms', '')} BR Home in {listing_data.get('city', '')}",
            "description": listing_data.get("description", ""),
            "property_type": listing_data.get("property_type", "residential"),
            "address": listing_data.get("address", ""),
            "city": listing_data.get("city", ""),
            "state": listing_data.get("state", ""),
            "zip_code": listing_data.get("zip_code", ""),
            "price": listing_data.get("price"),
            "bedrooms": listing_data.get("bedrooms"),
            "bathrooms": listing_data.get("bathrooms"),
            "square_feet": listing_data.get("square_feet"),
            "year_built": listing_data.get("year_built"),
            "mls_number": listing_data.get("mls_number"),
            "features": {"mls_features": listing_data.get("features", [])},
        }

    async def _import_images(
        self, db: AsyncSession, property_id: int, image_urls: List[str]
    ):
        """Download and import images from MLS listing."""
        async with httpx.AsyncClient() as client:
            for i, url in enumerate(image_urls[:20]):  # Limit to 20 images
                try:
                    response = await client.get(url)
                    if response.status_code == 200:
                        filename = f"mls_image_{i}.jpg"
                        await self.property_service.add_image(
                            db,
                            property_id,
                            response.content,
                            filename,
                            analyze=True,
                        )
                except Exception:
                    continue

    async def sync_listing(
        self, db: AsyncSession, mls_listing_id: int
    ) -> Optional[MLSListing]:
        """
        Sync an MLS listing with latest data.
        """
        result = await db.execute(
            select(MLSListing).where(MLSListing.id == mls_listing_id)
        )
        listing = result.scalar_one_or_none()

        if not listing:
            return None

        # Fetch updated data
        updated_data = await self._fetch_mls_listing(
            listing.mls_number, listing.mls_provider
        )

        # Update listing
        listing.raw_data = updated_data
        from datetime import datetime
        listing.last_synced = datetime.utcnow()

        await db.commit()

        return listing

    async def search_mls(
        self,
        provider: MLSProvider,
        city: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        bedrooms: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search MLS for listings matching criteria.

        Note: In production, this would query actual MLS APIs.
        """
        # Return mock search results
        return [
            {
                "mls_number": "MLS123456",
                "address": "123 Main St",
                "city": city or "Los Angeles",
                "price": 500000,
                "bedrooms": bedrooms or 3,
            }
        ]


class PlatformPublisher:
    """Service for publishing tours to external platforms."""

    async def publish_to_platform(
        self,
        tour_id: int,
        platform: str,
        credentials: Dict[str, str],
    ) -> Dict[str, Any]:
        """
        Publish a tour to an external platform.

        Args:
            tour_id: ID of the tour to publish
            platform: Target platform (zillow, youtube, etc.)
            credentials: Platform API credentials

        Returns:
            Publishing result with URLs
        """
        publishers = {
            "zillow": self._publish_to_zillow,
            "youtube": self._publish_to_youtube,
            "vimeo": self._publish_to_vimeo,
        }

        publisher = publishers.get(platform)
        if not publisher:
            raise ValueError(f"Unsupported platform: {platform}")

        return await publisher(tour_id, credentials)

    async def _publish_to_zillow(
        self, tour_id: int, credentials: Dict[str, str]
    ) -> Dict[str, Any]:
        """Publish tour to Zillow."""
        # In production, use Zillow API
        return {
            "platform": "zillow",
            "status": "published",
            "url": f"https://zillow.com/tours/{tour_id}",
        }

    async def _publish_to_youtube(
        self, tour_id: int, credentials: Dict[str, str]
    ) -> Dict[str, Any]:
        """Publish tour to YouTube."""
        # In production, use YouTube Data API
        return {
            "platform": "youtube",
            "status": "published",
            "url": f"https://youtube.com/watch?v={tour_id}",
        }

    async def _publish_to_vimeo(
        self, tour_id: int, credentials: Dict[str, str]
    ) -> Dict[str, Any]:
        """Publish tour to Vimeo."""
        # In production, use Vimeo API
        return {
            "platform": "vimeo",
            "status": "published",
            "url": f"https://vimeo.com/{tour_id}",
        }
