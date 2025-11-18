"""
Tour management routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.api.deps import get_current_user, get_current_user_optional
from backend.schemas.tour import (
    TourCreate,
    TourUpdate,
    TourResponse,
    TourListResponse,
    TourGenerateRequest,
    TourAnalysisResponse,
)
from backend.services.tour_service import TourService
from backend.services.property_service import PropertyService
from backend.models.user import User

router = APIRouter()


@router.post("/generate", response_model=TourResponse, status_code=status.HTTP_201_CREATED)
async def generate_tour(
    request: TourGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate a new virtual tour."""
    # Check property ownership
    property_service = PropertyService()
    property_obj = await property_service.get_property(db, request.property_id)

    if not property_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found",
        )
    if property_obj.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create tour for this property",
        )

    # Check tours remaining
    if current_user.tours_remaining <= 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tours remaining in your plan",
        )

    # Generate tour
    tour_service = TourService()
    tour = await tour_service.generate_tour(db, request, current_user.id)

    # Decrement tours remaining
    current_user.tours_remaining -= 1
    await db.commit()

    return tour


@router.get("", response_model=TourListResponse)
async def list_tours(
    page: int = 1,
    size: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List tours for the current user."""
    service = TourService()
    skip = (page - 1) * size
    tours, total = await service.get_tours(db, current_user.id, skip, size)

    return TourListResponse(
        items=tours,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size,
    )


@router.get("/stats")
async def get_tour_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get tour statistics for the current user."""
    service = TourService()
    stats = await service.get_tour_stats(db, current_user.id)
    return stats


@router.get("/{tour_id}", response_model=TourResponse)
async def get_tour(
    tour_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a tour by ID."""
    service = TourService()
    tour = await service.get_tour(db, tour_id)

    if not tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tour not found",
        )

    if tour.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this tour",
        )

    return tour


@router.put("/{tour_id}", response_model=TourResponse)
async def update_tour(
    tour_id: int,
    tour_data: TourUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a tour."""
    service = TourService()
    tour = await service.get_tour(db, tour_id)

    if not tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tour not found",
        )
    if tour.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this tour",
        )

    updated = await service.update_tour(db, tour_id, tour_data)
    return updated


@router.delete("/{tour_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tour(
    tour_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a tour."""
    service = TourService()
    tour = await service.get_tour(db, tour_id)

    if not tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tour not found",
        )
    if tour.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this tour",
        )

    await service.delete_tour(db, tour_id)


@router.post("/{property_id}/analyze", response_model=TourAnalysisResponse)
async def analyze_for_tour(
    property_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Analyze property images for tour generation."""
    # Check ownership
    property_service = PropertyService()
    property_obj = await property_service.get_property(db, property_id)

    if not property_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found",
        )
    if property_obj.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized",
        )

    tour_service = TourService()
    analysis = await tour_service.analyze_for_tour(db, property_id)

    return TourAnalysisResponse(**analysis)


@router.get("/{tour_id}/view")
async def view_tour(
    tour_id: int,
    user: User = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    """View a tour (public endpoint that increments view count)."""
    service = TourService()
    tour = await service.get_tour(db, tour_id)

    if not tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tour not found",
        )

    # Increment view count
    await service.increment_view_count(db, tour_id)

    return {
        "id": tour.id,
        "title": tour.title,
        "video_url": tour.video_url or f"/outputs/{tour.id}/tour_{tour.id}.mp4",
        "thumbnail_url": tour.thumbnail_path,
        "duration": tour.duration,
    }


@router.post("/{tour_id}/regenerate", response_model=TourResponse)
async def regenerate_tour(
    tour_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Regenerate a tour with updated settings."""
    service = TourService()
    tour = await service.get_tour(db, tour_id)

    if not tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tour not found",
        )
    if tour.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized",
        )

    # Create generation request from existing tour
    request = TourGenerateRequest(
        property_id=tour.property_id,
        title=tour.title,
        style_type=tour.style_type.value if hasattr(tour.style_type, 'value') else tour.style_type,
        image_ids=tour.tour_path,
        feature_emphasis=tour.feature_emphasis,
        include_branding=tour.include_branding,
        include_audio=True,
    )

    # Regenerate
    new_tour = await service.generate_tour(db, request, current_user.id)
    return new_tour
