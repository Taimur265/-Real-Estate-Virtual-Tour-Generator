"""
Property and related models.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Text, JSON, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from backend.database import Base


class PropertyType(str, enum.Enum):
    """Types of properties."""
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    LAND = "land"
    MULTI_FAMILY = "multi_family"


class PropertyStatus(str, enum.Enum):
    """Property listing status."""
    ACTIVE = "active"
    PENDING = "pending"
    SOLD = "sold"
    OFF_MARKET = "off_market"


class RoomType(str, enum.Enum):
    """Types of rooms in a property."""
    LIVING_ROOM = "living_room"
    KITCHEN = "kitchen"
    DINING_ROOM = "dining_room"
    BEDROOM = "bedroom"
    BATHROOM = "bathroom"
    OFFICE = "office"
    GARAGE = "garage"
    BASEMENT = "basement"
    ATTIC = "attic"
    OUTDOOR = "outdoor"
    POOL = "pool"
    GYM = "gym"
    OTHER = "other"


class Property(Base):
    """Property listing model."""

    __tablename__ = "properties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

    # Basic Information
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    property_type: Mapped[PropertyType] = mapped_column(
        Enum(PropertyType), default=PropertyType.RESIDENTIAL
    )
    status: Mapped[PropertyStatus] = mapped_column(
        Enum(PropertyStatus), default=PropertyStatus.ACTIVE
    )

    # Location
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(20), nullable=False)
    country: Mapped[str] = mapped_column(String(100), default="USA")
    latitude: Mapped[float] = mapped_column(Float, nullable=True)
    longitude: Mapped[float] = mapped_column(Float, nullable=True)

    # Property Details
    price: Mapped[float] = mapped_column(Float, nullable=True)
    bedrooms: Mapped[int] = mapped_column(Integer, nullable=True)
    bathrooms: Mapped[float] = mapped_column(Float, nullable=True)
    square_feet: Mapped[int] = mapped_column(Integer, nullable=True)
    lot_size: Mapped[float] = mapped_column(Float, nullable=True)
    year_built: Mapped[int] = mapped_column(Integer, nullable=True)

    # Features (stored as JSON)
    features: Mapped[dict] = mapped_column(JSON, default=dict)
    amenities: Mapped[list] = mapped_column(JSON, default=list)

    # MLS Information
    mls_number: Mapped[str] = mapped_column(String(50), nullable=True, index=True)
    mls_source: Mapped[str] = mapped_column(String(100), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    owner = relationship("User", back_populates="properties")
    images = relationship("PropertyImage", back_populates="property", cascade="all, delete-orphan")
    floor_plans = relationship("FloorPlan", back_populates="property", cascade="all, delete-orphan")
    tours = relationship("Tour", back_populates="property", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Property {self.title} - {self.address}>"


class PropertyImage(Base):
    """Images associated with a property."""

    __tablename__ = "property_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    property_id: Mapped[int] = mapped_column(Integer, ForeignKey("properties.id"), nullable=False)

    # Image Information
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=True)
    thumbnail_path: Mapped[str] = mapped_column(String(500), nullable=True)

    # Metadata
    room_type: Mapped[RoomType] = mapped_column(Enum(RoomType), nullable=True)
    caption: Mapped[str] = mapped_column(String(500), nullable=True)
    order: Mapped[int] = mapped_column(Integer, default=0)
    is_primary: Mapped[bool] = mapped_column(default=False)

    # Analysis Results (populated by spatial intelligence)
    detected_features: Mapped[dict] = mapped_column(JSON, default=dict)
    spatial_data: Mapped[dict] = mapped_column(JSON, default=dict)
    quality_score: Mapped[float] = mapped_column(Float, nullable=True)

    # Image dimensions
    width: Mapped[int] = mapped_column(Integer, nullable=True)
    height: Mapped[int] = mapped_column(Integer, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    property = relationship("Property", back_populates="images")

    def __repr__(self):
        return f"<PropertyImage {self.filename}>"


class FloorPlan(Base):
    """Floor plan images for a property."""

    __tablename__ = "floor_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    property_id: Mapped[int] = mapped_column(Integer, ForeignKey("properties.id"), nullable=False)

    # File Information
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)

    # Floor Information
    floor_number: Mapped[int] = mapped_column(Integer, default=1)
    floor_name: Mapped[str] = mapped_column(String(100), nullable=True)

    # Analysis Results
    room_layout: Mapped[dict] = mapped_column(JSON, default=dict)
    traffic_flow: Mapped[dict] = mapped_column(JSON, default=dict)
    spatial_relationships: Mapped[dict] = mapped_column(JSON, default=dict)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    property = relationship("Property", back_populates="floor_plans")

    def __repr__(self):
        return f"<FloorPlan {self.filename} - Floor {self.floor_number}>"
