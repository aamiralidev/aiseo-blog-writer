"""
FastAPI application entry point for SEO Writer API.

This is the main application file that initializes FastAPI,
registers routes, middleware, and starts the server.

Run:
    uvicorn app:app --reload --port 8000

Install:
    pip install -r requirements.txt
"""
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.dependencies import get_settings
from api.middleware import ErrorHandlerMiddleware, RequestLoggingMiddleware
from api.routes import generate, jobs
from core.logging import get_logger

# Initialize settings and logger
settings = get_settings()
logger = get_logger(__name__, settings.LOG_LEVEL)

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description=(
        "SEO Writer Agent API - Generate SEO-optimized blog content using AI. "
        "Leverages SerpAPI for search insights and OpenAI for content generation."
    ),
)

# Add CORS middleware (open for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Open for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(ErrorHandlerMiddleware)

# Register routes
app.include_router(generate.router, tags=["Blog Generation"])
app.include_router(jobs.router)

# Startup event
@app.on_event("startup")
async def startup_event():
    """Log startup information."""
    logger.info(
        "Starting SEO Writer API",
        context={
            "title": settings.API_TITLE,
            "version": settings.API_VERSION,
            "llm_provider": settings.LLM_PROVIDER,
            "llm_model": settings.LLM_MODEL
        }
    )

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown information."""
    logger.info("Shutting down SEO Writer API")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )
