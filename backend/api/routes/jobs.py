"""
Job management routes.
Handles job creation, status tracking, results, and revisions.
"""
from uuid import UUID
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, Path

from api.dependencies import get_job_service
from core.logging import get_logger
from models.jobs import (
    JobCreateRequest,
    JobRevisionRequest,
    JobStatusResponse,
    JobResultResponse,
    JobListResponse,
    JobStatus,
    IterationSummary
)
from services.job_service import JobService

logger = get_logger(__name__)

router = APIRouter(prefix="/jobs", tags=["Job Management"])


@router.post(
    "",
    response_model=JobStatusResponse,
    summary="Create a new blog generation job",
    description="Submit a blog generation request and receive a job ID for tracking"
)
async def create_job(
    request: JobCreateRequest,
    job_service: JobService = Depends(get_job_service)
) -> JobStatusResponse:
    """
    Create a new blog generation job.
    
    The job will be processed in the background. Use the returned job_id
    to check status and retrieve results when complete.
    
    Args:
        request: Job creation request
        job_service: Job service instance
        
    Returns:
        Job status with job_id and task_id
    """
    logger.info("Creating new job via API", context={"topic": request.topic})
    
    try:
        return job_service.create_job(request)
    except Exception as e:
        logger.error(
            "Failed to create job",
            context={"error": str(e)},
            exc_info=True
        )
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/revisions",
    response_model=JobStatusResponse,
    summary="Create a revision of an existing job",
    description="Request a revision with modified settings, reusing context from previous iteration"
)
async def create_revision(
    request: JobRevisionRequest,
    job_service: JobService = Depends(get_job_service)
) -> JobStatusResponse:
    """
    Create a revision of an existing job.
    
    This creates a new iteration that reuses SERP data and inferred settings
    from the previous iteration, but applies new user overrides.
    
    Args:
        request: Revision request with task_id and overrides
        job_service: Job service instance
        
    Returns:
        Job status for new iteration
    """
    logger.info(
        "Creating job revision via API",
        context={"task_id": str(request.task_id)}
    )
    
    try:
        return job_service.create_revision(request)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(
            "Failed to create revision",
            context={"error": str(e)},
            exc_info=True
        )
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/{job_id}/status",
    response_model=JobStatusResponse,
    summary="Get job status",
    description="Check the current status and progress of a job"
)
async def get_job_status(
    job_id: str = Path(..., description="Job ID (Celery task ID)"),
    job_service: JobService = Depends(get_job_service)
) -> JobStatusResponse:
    """
    Get job status by job ID.
    
    Returns current status, progress, and any error information.
    
    Args:
        job_id: Celery task ID
        job_service: Job service instance
        
    Returns:
        Job status response
    """
    status = job_service.get_job_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    return status


@router.get(
    "/task/{task_id}/status",
    response_model=JobStatusResponse,
    summary="Get job status by task ID",
    description="Check status using persistent task ID (works across iterations)"
)
async def get_job_status_by_task_id(
    task_id: UUID = Path(..., description="Persistent task ID"),
    job_service: JobService = Depends(get_job_service)
) -> JobStatusResponse:
    """
    Get job status by persistent task ID.
    
    This endpoint works across all iterations of a job.
    
    Args:
        task_id: Persistent task ID
        job_service: Job service instance
        
    Returns:
        Job status response
    """
    status = job_service.get_job_status_by_task_id(task_id)
    if not status:
        raise HTTPException(
            status_code=404,
            detail=f"Job with task_id {task_id} not found"
        )
    
    return status


@router.get(
    "/{job_id}/result",
    response_model=JobResultResponse,
    summary="Get job result",
    description="Retrieve the generated blog content and metadata (only for completed jobs)"
)
async def get_job_result(
    job_id: str = Path(..., description="Job ID (Celery task ID)"),
    job_service: JobService = Depends(get_job_service)
) -> JobResultResponse:
    """
    Get job result.
    
    Only available for completed jobs. Returns the generated HTML content,
    settings used, and metadata.
    
    Args:
        job_id: Celery task ID
        job_service: Job service instance
        
    Returns:
        Job result response
    """
    result = job_service.get_job_result(job_id)
    if not result:
        # Check if job exists
        status = job_service.get_job_status(job_id)
        if not status:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
        
        # Job exists but not completed
        raise HTTPException(
            status_code=400,
            detail=f"Job is not completed yet. Current status: {status.status}"
        )
    
    return result


@router.post(
    "/{job_id}/retry",
    response_model=JobStatusResponse,
    summary="Retry a failed job",
    description="Restart a failed or crashed job from the step where it failed"
)
async def retry_job(
    job_id: str = Path(..., description="Job ID (Celery task ID)"),
    job_service: JobService = Depends(get_job_service)
) -> JobStatusResponse:
    """
    Retry a failed job.
    
    Restarts the job from the step where it failed, reusing any
    successfully completed intermediate results.
    
    Args:
        job_id: Celery task ID
        job_service: Job service instance
        
    Returns:
        Updated job status
    """
    logger.info("Retrying job via API", context={"job_id": job_id})
    
    try:
        return job_service.retry_job(job_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(
            "Failed to retry job",
            context={"error": str(e)},
            exc_info=True
        )
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "",
    response_model=JobListResponse,
    summary="List jobs",
    description="List all jobs with pagination and optional status filter"
)
async def list_jobs(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(50, ge=1, le=100, description="Number of jobs per page"),
    status: Optional[JobStatus] = Query(None, description="Filter by status"),
    job_service: JobService = Depends(get_job_service)
) -> JobListResponse:
    """
    List jobs with pagination.
    
    Args:
        page: Page number
        page_size: Jobs per page
        status: Optional status filter
        job_service: Job service instance
        
    Returns:
        List of jobs
    """
    print("CAlling job service")
    return job_service.list_jobs(page, page_size, status)


@router.get(
    "/task/{task_id}/iterations",
    response_model=List[IterationSummary],
    summary="Get all iterations for a job",
    description="Retrieve all iterations for a job by task ID"
)
async def get_job_iterations(
    task_id: UUID = Path(..., description="Persistent task ID"),
    job_service: JobService = Depends(get_job_service)
) -> List[IterationSummary]:
    """
    Get all iterations for a job.
    
    Args:
        task_id: Persistent task ID
        job_service: Job service instance
        
    Returns:
        List of iteration summaries
    """
    iterations = job_service.get_job_iterations(task_id)
    if iterations is None:
        raise HTTPException(
            status_code=404,
            detail=f"Job with task_id {task_id} not found"
        )
    
    return iterations


@router.get(
    "/task/{task_id}/iteration/{iteration_id}/result",
    response_model=JobResultResponse,
    summary="Get result for a specific iteration",
    description="Retrieve the result for a specific iteration by task ID and iteration ID"
)
async def get_iteration_result(
    task_id: UUID = Path(..., description="Persistent task ID"),
    iteration_id: UUID = Path(..., description="Iteration ID"),
    job_service: JobService = Depends(get_job_service)
) -> JobResultResponse:
    """
    Get result for a specific iteration.
    
    Args:
        task_id: Persistent task ID
        iteration_id: Iteration ID
        job_service: Job service instance
        
    Returns:
        Job result response
    """
    result = job_service.get_iteration_result(task_id, iteration_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"Result not found for iteration {iteration_id}"
        )
    
    return result
