"""
Configuration management for SEO Writer API.
Centralizes all environment variables and constants.
"""
import os
from typing import Literal, Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    SERPAPI_KEY: str = Field(..., description="SerpAPI key for search results")
    OPENAI_API_KEY: str = Field(..., description="OpenAI API key")
    
    # LLM Configuration
    LLM_PROVIDER: str = Field(default="openai", description="LLM provider (openai, anthropic, etc.)")
    LLM_MODEL: str = Field(default="gpt-5-mini", description="Model name for content generation")
    OPENAI_MODEL: str = Field(default="gpt-5-mini", description="Model for context analysis")
    
    # SERP Configuration
    SERP_TOP_RESULTS: int = Field(default=10, description="Number of SERP results to fetch")
    SERP_PAGE_SIZE: int = Field(default=10, description="Results per page")
    SERP_MAX_PAGES: int = Field(default=3, description="Maximum pages to fetch")
    SERP_DEFAULT_HL: str = Field(default="en", description="Default language")
    SERP_DEFAULT_GL: str = Field(default="us", description="Default geo-location")
    
    # Content Generation Limits
    MAX_COVERAGE_TOPICS: int = Field(default=12, description="Maximum coverage topics to extract")
    MAX_COVERAGE_KEYWORDS: int = Field(default=25, description="Maximum coverage keywords to extract")
    MAX_INTERNAL_LINKS: int = Field(default=10, description="Maximum internal links allowed")
    MAX_EXTERNAL_LINKS: int = Field(default=10, description="Maximum external links allowed")
    
    # LLM Temperature Settings
    LLM_TEMP_TITLE: float = Field(default=0.4, description="Temperature for title generation")
    LLM_TEMP_COVERAGE: float = Field(default=0.2, description="Temperature for coverage extraction")
    LLM_TEMP_SETTINGS: float = Field(default=0.3, description="Temperature for settings inference")
    LLM_TEMP_GENERATION: float = Field(default=0.2, description="Temperature for blog generation")
    
    # API Configuration
    API_TITLE: str = Field(default="SEO Writer Agent API", description="API title")
    API_VERSION: str = Field(default="0.4.0", description="API version")
    API_TIMEOUT: int = Field(default=30, description="HTTP client timeout in seconds")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    
    # Redis Configuration (for Celery)
    REDIS_HOST: str = Field(default="172.16.19.75", description="Redis host")
    REDIS_PORT: int = Field(default=6379, description="Redis port")
    REDIS_DB: int = Field(default=0, description="Redis database number")
    REDIS_PASSWORD: Optional[str] = Field(default=None, description="Redis password (if required)")
    
    # Job Management
    JOB_RESULT_TTL: int = Field(default=86400, description="Job result TTL in seconds (24 hours)")
    MAX_RETRY_ATTEMPTS: int = Field(default=3, description="Maximum retry attempts for failed jobs")
    QUERY_KEYWORD_MAX_WORDS : int = Field(default=3, description="Maximum retry attempts for failed jobs")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Constants that don't need to be configurable
TITLE_CHAR_RANGE = (50, 70)
META_DESC_CHAR_RANGE = (140, 160)

# Allowed literal types (for validation)
ALLOWED_TONES: tuple = ("emotional", "neutral", "formal", "conversational", "persuasive")
ALLOWED_VOICES: tuple = ("first_person", "second_person", "third_person")
ALLOWED_STYLES: tuple = ("conversational", "essay", "storytelling", "instructional", "motivational", "listicle")
ALLOWED_READABILITY: tuple = ("simple", "medium", "advanced")
ALLOWED_INTENTS: tuple = ("educate", "convert", "inspire", "inform")
ALLOWED_FRAMEWORKS: tuple = ("bootstrap5", "tailwindcss")


def get_settings() -> Settings:
    """
    Get application settings with validation.
    Raises ValueError if required environment variables are missing.
    """
    try:
        return Settings()
    except Exception as e:
        raise ValueError(
            f"Configuration error: {str(e)}\n"
            "Please ensure all required environment variables are set. "
            "See .env.example for reference."
        ) from e


# Singleton instance
_settings: Settings | None = None


def load_settings() -> Settings:
    """Load and cache settings singleton."""
    global _settings
    if _settings is None:
        _settings = get_settings()
    return _settings
