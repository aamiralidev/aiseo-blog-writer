"""
API dependencies for dependency injection.
Provides singleton instances of services.
"""
from functools import lru_cache

from core.config import Settings, load_settings
from core.logging import get_logger
from services.serp_service import SerpService
from services.llm_service import LLMService
from services.context_service import ContextService
from services.blog_service import BlogService
from services.job_service import JobService
from repositories.job_repository import JobRepository

logger = get_logger(__name__)


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return load_settings()


@lru_cache()
def get_serp_service() -> SerpService:
    """Get cached SERP service instance."""
    settings = get_settings()
    return SerpService(settings)


@lru_cache()
def get_llm_service() -> LLMService:
    """Get cached LLM service instance."""
    settings = get_settings()
    return LLMService(settings)


@lru_cache()
def get_context_service() -> ContextService:
    """Get cached context service instance."""
    settings = get_settings()
    serp_service = get_serp_service()
    llm_service = get_llm_service()
    return ContextService(settings, serp_service, llm_service)


@lru_cache()
def get_blog_service() -> BlogService:
    """Get cached blog service instance."""
    settings = get_settings()
    context_service = get_context_service()
    llm_service = get_llm_service()
    return BlogService(settings, context_service, llm_service)


@lru_cache()
def get_job_repository() -> JobRepository:
    """Get cached job repository instance."""
    settings = get_settings()
    return JobRepository(settings)


@lru_cache()
def get_job_service() -> JobService:
    """Get cached job service instance."""
    settings = get_settings()
    job_repo = get_job_repository()
    return JobService(settings, job_repo)
