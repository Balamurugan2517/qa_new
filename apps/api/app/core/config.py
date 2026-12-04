"""Configuration settings for the UWTP API.
Aligned for Neon PostgreSQL and S3-compatible / local evidence storage.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Server settings
    APP_NAME: str = "Universal Website Testing Platform"
    APP_VERSION: str = "0.2.0"
    API_PORT: int = 8011
    FRONTEND_URL: str = "http://localhost:3000"

    # Database - Supports Neon PostgreSQL (postgresql://...?sslmode=require) or local SQLite
    DATABASE_URL: str = "sqlite:///./uwtp.db"

    # Evidence / Screenshot / Log Storage (local or s3-compatible)
    STORAGE_BACKEND: str = "local"  # "local" or "s3"
    LOCAL_STORAGE_DIR: str = "./evidence_storage"
    S3_ENDPOINT_URL: Optional[str] = None
    S3_BUCKET: Optional[str] = None
    S3_ACCESS_KEY_ID: Optional[str] = None
    S3_SECRET_ACCESS_KEY: Optional[str] = None
    S3_REGION: str = "us-east-1"

    # Redis for Celery (optional)
    REDIS_SERVER: str = "localhost"
    REDIS_PORT: int = 6379

    # Security
    SECRET_KEY: str = "local-dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "UWTP"

    # CORS Origins
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://*.vercel.app",
        "https://*.neon.tech",
    ]

    TESTING: bool = False
    MAX_WORKERS: int = 4

    @property
    def normalized_database_url(self) -> str:
        url = (self.DATABASE_URL or "sqlite:///./uwtp.db").strip()
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        return url


settings = Settings()
FASTAPI_TELEMETRY_ENABLED: bool = False
