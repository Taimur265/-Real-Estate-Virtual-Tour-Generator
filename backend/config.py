"""
Application configuration settings.
"""

from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = "Real Estate Virtual Tour Generator"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "change-me-in-production"

    # Database
    database_url: str = "sqlite+aiosqlite:///./virtual_tours.db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Storage
    upload_dir: str = "./uploads"
    output_dir: str = "./outputs"
    temp_dir: str = "./temp"
    max_upload_size: int = 104857600  # 100MB

    # Video Generation
    default_video_width: int = 1920
    default_video_height: int = 1080
    default_fps: int = 30
    default_transition_duration: float = 1.5
    default_image_duration: float = 5.0

    # Audio
    default_background_music_volume: float = 0.3
    default_ambient_volume: float = 0.2

    # API Keys
    mls_api_key: str = ""
    zillow_api_key: str = ""
    openai_api_key: str = ""

    # JWT
    jwt_secret_key: str = "jwt-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # CORS
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
