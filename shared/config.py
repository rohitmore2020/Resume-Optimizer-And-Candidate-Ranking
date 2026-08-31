import os
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Production-grade application configuration using Pydantic BaseSettings.
    Automatically validates and type-casts environment variables.
    """
    # Application runtime
    APP_NAME: str = "AI Resume Optimizer & Candidate Ranking Platform"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = Field(default="development", description="Runtime environment: development | staging | production | test")
    DEBUG: bool = Field(default=True, description="Debug mode")
    API_PORT: int = Field(default=8000, description="Backend API port")
    WEB_PORT: int = Field(default=3000, description="Frontend port")
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
    ]
    
    # Database Configuration (PostgreSQL / SQLite fallback for local testing)
    DATABASE_URL: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/resume_optimizer",
        description="SQLAlchemy Database URL"
    )
    DB_POOL_SIZE: int = Field(default=10, description="Database connection pool size")
    DB_MAX_OVERFLOW: int = Field(default=20, description="Database max connection overflow")
    
    # Redis Cache Configuration
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL for caching and rate limiting"
    )
    REDIS_CACHE_TTL_SECONDS: int = Field(default=3600, description="Default cache TTL (1 hour)")
    
    # Authentication & JWT Security
    JWT_SECRET_KEY: str = Field(
        default="change-this-in-production-super-secret-key-32chars-min!",
        description="Cryptographic secret key for signing JWT tokens"
    )
    JWT_ALGORITHM: str = Field(default="HS256", description="JWT encryption algorithm")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=120, description="Access token expiration in minutes")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="Refresh token expiration in days")
    
    # OpenAI & AI Engine Configuration
    OPENAI_API_KEY: Optional[str] = Field(default="", description="OpenAI API Key (optional, falls back to heuristic engine)")
    OPENAI_MODEL: str = Field(default="gpt-4o-mini", description="OpenAI Model for resume optimization")
    
    # Upload limits
    MAX_UPLOAD_SIZE_MB: int = Field(default=10, description="Maximum allowed resume upload size in Megabytes")
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".docx", ".txt"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

# Global singleton settings instance
settings = Settings()
