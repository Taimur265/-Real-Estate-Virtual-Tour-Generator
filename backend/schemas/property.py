"""
Property-related Pydantic schemas.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class PropertyImageCreate(BaseModel):
    """Schema for creating a property image."""
    room_type: Optional[str] = None
    caption: Optional[str] = None
    order: int = 0
    is_primary: bool = False


class PropertyImageResponse(BaseModel):
    """Schema for property image response."""
    id: int
    property_id: int
    filename: str
    file_path: str
    url: Optional[str] = None
    thumbnail_path: Optional[str] = None
    room_type: Optional[str] = None
    caption: Optional[str] = None
    order: int
    is_primary: bool
    detected_features: Dict[str, Any] = {}
    spatial_data: Dict[str, Any] = {}
    quality_score: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PropertyBase(BaseModel):
    """Base schema for property data."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    property_type: str = "residential"
    status: str = "active"
    address: str = Field(..., min_length=1, max_length=500)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    zip_code: str = Field(..., min_length=1, max_length=20)
    country: str = "USA"
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    price: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[float] = None
    square_feet: Optional[int] = None
    lot_size: Optional[float] = None
    year_built: Optional[int] = None
    features: Dict[str, Any] = {}
    amenities: List[str] = []
    mls_number: Optional[str] = None
    mls_source: Optional[str] = None


class PropertyCreate(PropertyBase):
    """Schema for creating a property."""
    pass


class PropertyUpdate(BaseModel):
    """Schema for updating a property."""
    title: Optional[str] = None
    description: Optional[str] = None
    property_type: Optional[str] = None
    status: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    price: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[float] = None
    square_feet: Optional[int] = None
    lot_size: Optional[float] = None
    year_built: Optional[int] = None
    features: Optional[Dict[str, Any]] = None
    amenities: Optional[List[str]] = None


class PropertyResponse(PropertyBase):
    """Schema for property response."""
    id: int
    owner_id: int
    images: List[PropertyImageResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PropertyListResponse(BaseModel):
    """Schema for paginated property list response."""
    items: List[PropertyResponse]
    total: int
    page: int
    size: int
    pages: int
