"""
Tour-related Pydantic schemas.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class TourSegmentCreate(BaseModel):
    """Schema for creating a tour segment."""
    image_id: int
    order: int
    duration: float = 5.0
    start_zoom: float = 1.0
    end_zoom: float = 1.1
    pan_x: float = 0.0
    pan_y: float = 0.0
    transition_type: str = "crossfade"
    transition_duration: float = 1.0
    text_overlay: Optional[str] = None
    text_position: str = "bottom_center"


class TourSegmentResponse(BaseModel):
    """Schema for tour segment response."""
    id: int
    tour_id: int
    image_id: int
    order: int
    duration: float
    start_zoom: float
    end_zoom: float
    pan_x: float
    pan_y: float
    transition_type: str
    transition_duration: float
    text_overlay: Optional[str]
    text_position: str

    class Config:
        from_attributes = True


class TourBase(BaseModel):
    """Base schema for tour data."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    style_type: str = "modern"
    resolution_width: int = 1920
    resolution_height: int = 1080
    fps: int = 30
    music_volume: float = 0.3
    include_ambient: bool = True
    ambient_volume: float = 0.2
    include_voiceover: bool = False
    voiceover_text: Optional[str] = None
    include_branding: bool = True
    intro_text: Optional[str] = None
    outro_text: Optional[str] = None
    watermark_position: str = "bottom_right"


class TourCreate(TourBase):
    """Schema for creating a tour."""
    property_id: int
    tour_path: List[int] = []  # Ordered list of image IDs
    feature_emphasis: List[str] = []


class TourUpdate(BaseModel):
    """Schema for updating a tour."""
    title: Optional[str] = None
    description: Optional[str] = None
    style_type: Optional[str] = None
    resolution_width: Optional[int] = None
    resolution_height: Optional[int] = None
    fps: Optional[int] = None
    music_volume: Optional[float] = None
    include_ambient: Optional[bool] = None
    ambient_volume: Optional[float] = None
    include_voiceover: Optional[bool] = None
    voiceover_text: Optional[str] = None
    include_branding: Optional[bool] = None
    intro_text: Optional[str] = None
    outro_text: Optional[str] = None
    tour_path: Optional[List[int]] = None
    feature_emphasis: Optional[List[str]] = None


class TourResponse(TourBase):
    """Schema for tour response."""
    id: int
    property_id: int
    creator_id: int
    status: str
    duration: Optional[float]
    video_path: Optional[str]
    video_url: Optional[str]
    thumbnail_path: Optional[str]
    tour_path: List[int]
    feature_emphasis: List[str]
    view_count: int
    share_count: int
    processing_started_at: Optional[datetime]
    processing_completed_at: Optional[datetime]
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    segments: List[TourSegmentResponse] = []

    class Config:
        from_attributes = True


class TourGenerateRequest(BaseModel):
    """Schema for tour generation request."""
    property_id: int
    title: Optional[str] = None
    style_type: str = "modern"
    image_ids: Optional[List[int]] = None  # If not provided, use all images
    feature_emphasis: List[str] = []
    custom_style: Dict[str, Any] = {}
    include_branding: bool = True
    include_audio: bool = True
    target_duration: Optional[float] = None  # Auto-calculate if not provided


class TourPreviewRequest(BaseModel):
    """Schema for tour preview request."""
    tour_id: int
    max_duration: float = 30.0


class TourListResponse(BaseModel):
    """Schema for paginated tour list response."""
    items: List[TourResponse]
    total: int
    page: int
    size: int
    pages: int


class TourAnalysisResponse(BaseModel):
    """Schema for tour analysis results."""
    spatial_analysis: Dict[str, Any]
    feature_analysis: Dict[str, Any]
    recommendations: Dict[str, Any]
    suggested_path: List[int]
    estimated_duration: float
