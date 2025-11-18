"""
Tour and related models.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Text, JSON, Enum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from backend.database import Base


class TourStatus(str, enum.Enum):
    """Tour generation status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class TourStyleType(str, enum.Enum):
    """Predefined tour styles."""
    LUXURY = "luxury"
    MODERN = "modern"
    CLASSIC = "classic"
    FAMILY = "family"
    INVESTMENT = "investment"
    MINIMAL = "minimal"
    CINEMATIC = "cinematic"


class TransitionType(str, enum.Enum):
    """Types of transitions between scenes."""
    FADE = "fade"
    CROSSFADE = "crossfade"
    SLIDE_LEFT = "slide_left"
    SLIDE_RIGHT = "slide_right"
    ZOOM = "zoom"
    DISSOLVE = "dissolve"
    WIPE = "wipe"


class Tour(Base):
    """Generated virtual tour model."""

    __tablename__ = "tours"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    property_id: Mapped[int] = mapped_column(Integer, ForeignKey("properties.id"), nullable=False)
    creator_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

    # Tour Information
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    status: Mapped[TourStatus] = mapped_column(Enum(TourStatus), default=TourStatus.PENDING)

    # Style Settings
    style_type: Mapped[TourStyleType] = mapped_column(
        Enum(TourStyleType), default=TourStyleType.MODERN
    )
    custom_style: Mapped[dict] = mapped_column(JSON, default=dict)

    # Video Settings
    resolution_width: Mapped[int] = mapped_column(Integer, default=1920)
    resolution_height: Mapped[int] = mapped_column(Integer, default=1080)
    fps: Mapped[int] = mapped_column(Integer, default=30)
    duration: Mapped[float] = mapped_column(Float, nullable=True)  # Total duration in seconds

    # Output Files
    video_path: Mapped[str] = mapped_column(String(500), nullable=True)
    video_url: Mapped[str] = mapped_column(String(500), nullable=True)
    thumbnail_path: Mapped[str] = mapped_column(String(500), nullable=True)

    # Audio Settings
    background_music_id: Mapped[int] = mapped_column(Integer, nullable=True)
    music_volume: Mapped[float] = mapped_column(Float, default=0.3)
    include_ambient: Mapped[bool] = mapped_column(Boolean, default=True)
    ambient_volume: Mapped[float] = mapped_column(Float, default=0.2)
    include_voiceover: Mapped[bool] = mapped_column(Boolean, default=False)
    voiceover_text: Mapped[str] = mapped_column(Text, nullable=True)

    # Branding
    include_branding: Mapped[bool] = mapped_column(Boolean, default=True)
    intro_text: Mapped[str] = mapped_column(String(500), nullable=True)
    outro_text: Mapped[str] = mapped_column(String(500), nullable=True)
    watermark_position: Mapped[str] = mapped_column(String(50), default="bottom_right")

    # Tour Path
    tour_path: Mapped[list] = mapped_column(JSON, default=list)  # Ordered list of image IDs
    feature_emphasis: Mapped[list] = mapped_column(JSON, default=list)  # Features to highlight

    # Analytics
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    share_count: Mapped[int] = mapped_column(Integer, default=0)
    average_watch_time: Mapped[float] = mapped_column(Float, nullable=True)

    # Processing Information
    processing_started_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    processing_completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    property = relationship("Property", back_populates="tours")
    creator = relationship("User", back_populates="tours")
    segments = relationship("TourSegment", back_populates="tour", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Tour {self.title} - {self.status}>"


class TourSegment(Base):
    """Individual segments within a tour."""

    __tablename__ = "tour_segments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    tour_id: Mapped[int] = mapped_column(Integer, ForeignKey("tours.id"), nullable=False)
    image_id: Mapped[int] = mapped_column(Integer, ForeignKey("property_images.id"), nullable=False)

    # Segment Settings
    order: Mapped[int] = mapped_column(Integer, nullable=False)
    duration: Mapped[float] = mapped_column(Float, default=5.0)  # Duration in seconds

    # Camera Movement
    start_zoom: Mapped[float] = mapped_column(Float, default=1.0)
    end_zoom: Mapped[float] = mapped_column(Float, default=1.1)
    pan_x: Mapped[float] = mapped_column(Float, default=0.0)  # Pan from center (-1 to 1)
    pan_y: Mapped[float] = mapped_column(Float, default=0.0)

    # Transition to next segment
    transition_type: Mapped[TransitionType] = mapped_column(
        Enum(TransitionType), default=TransitionType.CROSSFADE
    )
    transition_duration: Mapped[float] = mapped_column(Float, default=1.0)

    # Overlays
    text_overlay: Mapped[str] = mapped_column(String(500), nullable=True)
    text_position: Mapped[str] = mapped_column(String(50), default="bottom_center")
    highlight_features: Mapped[list] = mapped_column(JSON, default=list)

    # Relationships
    tour = relationship("Tour", back_populates="segments")

    def __repr__(self):
        return f"<TourSegment {self.order} - Tour {self.tour_id}>"


class TourStyle(Base):
    """Custom tour style templates."""

    __tablename__ = "tour_styles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)

    # Style Information
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)

    # Visual Settings
    color_grading: Mapped[dict] = mapped_column(JSON, default=dict)
    transition_style: Mapped[TransitionType] = mapped_column(
        Enum(TransitionType), default=TransitionType.CROSSFADE
    )
    default_transition_duration: Mapped[float] = mapped_column(Float, default=1.0)
    default_segment_duration: Mapped[float] = mapped_column(Float, default=5.0)

    # Movement Settings
    pan_speed: Mapped[float] = mapped_column(Float, default=0.02)
    zoom_speed: Mapped[float] = mapped_column(Float, default=0.02)
    movement_style: Mapped[str] = mapped_column(String(50), default="smooth")

    # Text Settings
    font_family: Mapped[str] = mapped_column(String(100), default="Arial")
    font_size: Mapped[int] = mapped_column(Integer, default=48)
    font_color: Mapped[str] = mapped_column(String(7), default="#FFFFFF")
    text_shadow: Mapped[bool] = mapped_column(Boolean, default=True)

    # Audio Preferences
    music_genre: Mapped[str] = mapped_column(String(50), nullable=True)
    ambient_style: Mapped[str] = mapped_column(String(50), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def __repr__(self):
        return f"<TourStyle {self.name}>"
