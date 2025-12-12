"""Application configuration."""
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    # App metadata
    APP_NAME: str = "EmberBuild Back Office"
    API_V1_STR: str = "/api/v1"
    VERSION: str = "0.1.0"
    
    # Environment
    ENVIRONMENT: Literal["dev", "staging", "prod"] = "dev"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql+psycopg2://emberbuild:emberbuild@localhost:5432/emberbuild_backoffice"
    
    # Security
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION_USE_openssl_rand_hex_32"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    FIRST_SUPERUSER_EMAIL: str = "admin@emberbuild.local"
    FIRST_SUPERUSER_PASSWORD: str = "change_me"
    
    # CORS (can be configured later)
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000"]


settings = Settings()
