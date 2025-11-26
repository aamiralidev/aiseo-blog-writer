"""
Blog generation routes.
Handles blog generation requests.
"""
from datetime import datetime
from uuid import uuid4
from fastapi import APIRouter, Body, Depends

from api.dependencies import get_blog_service, get_settings
from core.config import Settings
from core.logging import get_logger
from models.requests import GenerateRequest
from models.responses import GenerateResponse, HealthResponse, MetaOut, ProposalRequests
from services.blog_service import BlogService

logger = get_logger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    return HealthResponse(
        status="ok",
        service=settings.API_TITLE,
        version=settings.API_VERSION,
        timestamp=datetime.utcnow()
    )


@router.post(
    "/generate",
    response_model=GenerateResponse,
    summary="Generate SEO-optimized blog post"
)
async def generate(
    request: GenerateRequest = Body(
        ...,
        example={
            "topic": "create your own AI agent that writes SEO-optimized blogs for you"
        }
    ),
    blog_service: BlogService = Depends(get_blog_service)
) -> GenerateResponse:
    """
    Generate an SEO-optimized blog post.
    
    Args:
        request: Blog generation request
        blog_service: Blog service instance
        
    Returns:
        Generated blog with metadata
    """
    request_id = uuid4()
    received_at = datetime.utcnow()
    
    logger.info(
        "Received blog generation request",
        context={"request_id": str(request_id), "topic": request.topic}
    )
    
    # Generate blog
    html, usage = await blog_service.generate_blog(request)
    
    logger.info(
        "Blog generation completed",
        context={"request_id": str(request_id)}
    )
    
    return GenerateResponse(
        request_id=request_id,
        received_at=received_at,
        blog=html,
        usage=usage,
        meta=MetaOut(),
        proposals=ProposalRequests()
    )
