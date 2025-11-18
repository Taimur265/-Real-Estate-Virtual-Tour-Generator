"""
Audio-related models for background music and ambient sounds.
"""

from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column
import enum

from backend.database import Base


class MusicGenre(str, enum.Enum):
    """Music genre categories."""
    AMBIENT = "ambient"
    CLASSICAL = "classical"
    JAZZ = "jazz"
    ACOUSTIC = "acoustic"
    ELECTRONIC = "electronic"
    CINEMATIC = "cinematic"
    CORPORATE = "corporate"
    UPBEAT = "upbeat"


class AmbientType(str, enum.Enum):
    """Types of ambient sounds."""
    CITY = "city"
    SUBURBAN = "suburban"
    RURAL = "rural"
    BEACH = "beach"
    FOREST = "forest"
    RAIN = "rain"
    BIRDS = "birds"
    FIREPLACE = "fireplace"
    KITCHEN = "kitchen"
    HVAC = "hvac"


class AudioTrack(Base):
    """Background music tracks for tours."""

    __tablename__ = "audio_tracks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Track Information
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    artist: Mapped[str] = mapped_column(String(255), nullable=True)
    genre: Mapped[MusicGenre] = mapped_column(Enum(MusicGenre), nullable=False)
    duration: Mapped[float] = mapped_column(Float, nullable=False)  # Duration in seconds

    # File Information
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=True)
    format: Mapped[str] = mapped_column(String(10), default="mp3")

    # Licensing
    license_type: Mapped[str] = mapped_column(String(100), default="royalty_free")
    attribution_required: Mapped[bool] = mapped_column(Boolean, default=False)
    attribution_text: Mapped[str] = mapped_column(String(500), nullable=True)

    # Metadata
    bpm: Mapped[int] = mapped_column(Integer, nullable=True)
    mood: Mapped[str] = mapped_column(String(100), nullable=True)
    is_loopable: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Usage Statistics
    use_count: Mapped[int] = mapped_column(Integer, default=0)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<AudioTrack {self.name} - {self.genre}>"


class AmbientSound(Base):
    """Ambient sound effects for spatial audio."""

    __tablename__ = "ambient_sounds"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Sound Information
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    ambient_type: Mapped[AmbientType] = mapped_column(Enum(AmbientType), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)

    # File Information
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    duration: Mapped[float] = mapped_column(Float, nullable=False)
    format: Mapped[str] = mapped_column(String(10), default="mp3")

    # Settings
    default_volume: Mapped[float] = mapped_column(Float, default=0.2)
    is_loopable: Mapped[bool] = mapped_column(Boolean, default=True)
    fade_in_duration: Mapped[float] = mapped_column(Float, default=1.0)
    fade_out_duration: Mapped[float] = mapped_column(Float, default=1.0)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<AmbientSound {self.name} - {self.ambient_type}>"
