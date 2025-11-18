"""
User model for authentication and authorization.
"""

from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database import Base


class User(Base):
    """User model for real estate professionals."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    company: Mapped[str] = mapped_column(String(255), nullable=True)
    phone: Mapped[str] = mapped_column(String(50), nullable=True)
    license_number: Mapped[str] = mapped_column(String(100), nullable=True)

    # Branding
    logo_url: Mapped[str] = mapped_column(String(500), nullable=True)
    brand_color: Mapped[str] = mapped_column(String(7), default="#2563eb")
    website: Mapped[str] = mapped_column(String(500), nullable=True)

    # Subscription
    subscription_tier: Mapped[str] = mapped_column(String(50), default="free")
    tours_remaining: Mapped[int] = mapped_column(Integer, default=3)
    subscription_expires: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    properties = relationship("Property", back_populates="owner")
    tours = relationship("Tour", back_populates="creator")

    def __repr__(self):
        return f"<User {self.email}>"
