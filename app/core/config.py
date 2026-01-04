"""
Core configuration module using Pydantic Settings.
Manages environment variables and application settings.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """
    # Application Info
    app_name: str = "Weather Dashboard API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # MongoDB Configuration
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "weather_dashboard"
    
    # API Configuration
    api_v1_prefix: str = "/api/v1"
    
    # CORS Configuration
    cors_origins: list[str] = ["*"]
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# Global settings instance
settings = Settings()
