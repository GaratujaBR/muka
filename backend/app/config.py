"""Configuration management for Vocalytics."""
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Vocalytics"
    app_version: str = "0.1.0"
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")
    debug: bool = False
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    
    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://vocalytics:vocalytics@localhost:5432/vocalytics",
        validation_alias="DATABASE_URL"
    )
    database_url_sync: str = Field(
        default="postgresql+psycopg2://vocalytics:vocalytics@localhost:5432/vocalytics",
        validation_alias="DATABASE_URL_SYNC"
    )
    
    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        validation_alias="REDIS_URL"
    )
    
    # File Storage
    upload_dir: Path = Path("./uploads")
    max_file_size_mb: int = Field(default=50, validation_alias="MAX_FILE_SIZE_MB")
    allowed_audio_formats: list[str] = ["mp3", "wav", "m4a", "flac", "ogg"]
    
    # Audio Processing
    sample_rate: int = 16000
    audio_chunk_duration: int = 300  # 5 minutes
    
    # LLM Configuration
    openai_api_key: Optional[str] = Field(default=None, validation_alias="OPENAI_API_KEY")
    llm_model: str = "gpt-4"
    llm_max_tokens: int = 500
    llm_temperature: float = 0.7
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
