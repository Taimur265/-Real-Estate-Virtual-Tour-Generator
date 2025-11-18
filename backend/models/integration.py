"""
Integration models for MLS and platform connections.
"""

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, Text, JSON, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column
import enum

from backend.database import Base


class MLSProvider(str, enum.Enum):
    """Supported MLS providers."""
    GENERIC = "generic"
    CRMLS = "crmls"
    BRIGHT_MLS = "bright_mls"
    STELLAR_MLS = "stellar_mls"
    NWMLS = "nwmls"
    CUSTOM = "custom"


class Platform(str, enum.Enum):
    """Supported publishing platforms."""
    ZILLOW = "zillow"
    REALTOR = "realtor"
    REDFIN = "redfin"
    TRULIA = "trulia"
    YOUTUBE = "youtube"
    VIMEO = "vimeo"
    CUSTOM = "custom"


class MLSListing(Base):
    """MLS listing data imported from external sources."""

    __tablename__ = "mls_listings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    property_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("properties.id"), nullable=True
    )
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

    # MLS Information
    mls_number: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    mls_provider: Mapped[MLSProvider] = mapped_column(
        Enum(MLSProvider), default=MLSProvider.GENERIC
    )

    # Raw Data
    raw_data: Mapped[dict] = mapped_column(JSON, default=dict)
    image_urls: Mapped[list] = mapped_column(JSON, default=list)

    # Import Status
    is_imported: Mapped[bool] = mapped_column(Boolean, default=False)
    import_error: Mapped[str] = mapped_column(Text, nullable=True)
    last_synced: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<MLSListing {self.mls_number}>"


class PlatformConnection(Base):
    """User connections to publishing platforms."""

    __tablename__ = "platform_connections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

    # Platform Information
    platform: Mapped[Platform] = mapped_column(Enum(Platform), nullable=False)
    platform_user_id: Mapped[str] = mapped_column(String(255), nullable=True)

    # Authentication
    access_token: Mapped[str] = mapped_column(Text, nullable=True)
    refresh_token: Mapped[str] = mapped_column(Text, nullable=True)
    token_expires: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # Settings
    auto_publish: Mapped[bool] = mapped_column(Boolean, default=False)
    publish_settings: Mapped[dict] = mapped_column(JSON, default=dict)

    # Status
    is_connected: Mapped[bool] = mapped_column(Boolean, default=True)
    last_used: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def __repr__(self):
        return f"<PlatformConnection {self.platform} - User {self.user_id}>"
