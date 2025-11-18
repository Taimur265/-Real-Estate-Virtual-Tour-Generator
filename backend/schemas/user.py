"""
User-related Pydantic schemas.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """Base schema for user data."""
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    company: Optional[str] = None
    phone: Optional[str] = None
    license_number: Optional[str] = None
    logo_url: Optional[str] = None
    brand_color: str = "#2563eb"
    website: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating a user."""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    """Schema for updating a user."""
    full_name: Optional[str] = None
    company: Optional[str] = None
    phone: Optional[str] = None
    license_number: Optional[str] = None
    logo_url: Optional[str] = None
    brand_color: Optional[str] = None
    website: Optional[str] = None
    password: Optional[str] = None


class UserResponse(UserBase):
    """Schema for user response."""
    id: int
    subscription_tier: str
    tours_remaining: int
    subscription_expires: Optional[datetime]
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class Token(BaseModel):
    """Schema for authentication token."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenPayload(BaseModel):
    """Schema for token payload."""
    sub: int  # User ID
    exp: datetime
