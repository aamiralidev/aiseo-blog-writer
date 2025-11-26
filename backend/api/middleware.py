"""
API middleware for request/response processing.
Handles errors, logging, and CORS.
"""
from datetime import datetime
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from core.exceptions import SEOWriterException
from core.logging import get_logger

logger = get_logger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Middleware for handling exceptions and returning structured error responses."""
    
    async def dispatch(self, request: Request, call_next):
        """
        Process request and handle exceptions.
        
        Args:
            request: Incoming request
            call_next: Next middleware/handler
            
        Returns:
            Response
        """
        try:
            response = await call_next(request)
            return response
        except SEOWriterException as e:
            logger.error(
                "Application error",
                context={
                    "path": request.url.path,
                    "method": request.method,
                    "error": e.message,
                    "status_code": e.status_code
                }
            )
            return JSONResponse(
                status_code=e.status_code,
                content={
                    **e.to_dict(),
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        except Exception as e:
            logger.error(
                "Unexpected error",
                context={
                    "path": request.url.path,
                    "method": request.method,
                    "error": str(e)
                },
                exc_info=True
            )
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": "InternalServerError",
                    "message": "An unexpected error occurred",
                    "details": {},
                    "timestamp": datetime.utcnow().isoformat()
                }
            )


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging requests and responses."""
    
    async def dispatch(self, request: Request, call_next):
        """
        Log request and response.
        
        Args:
            request: Incoming request
            call_next: Next middleware/handler
            
        Returns:
            Response
        """
        start_time = datetime.utcnow()
        
        logger.info(
            "Incoming request",
            context={
                "method": request.method,
                "path": request.url.path,
                "client": request.client.host if request.client else "unknown"
            }
        )
        
        response = await call_next(request)
        
        duration = (datetime.utcnow() - start_time).total_seconds()
        
        logger.info(
            "Request completed",
            context={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_seconds": round(duration, 3)
            }
        )
        
        return response
