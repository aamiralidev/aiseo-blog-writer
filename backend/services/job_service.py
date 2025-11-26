"""
Job service for managing blog generation jobs.
Handles job creation, status tracking, and revisions.
"""
from datetime import datetime
from uuid import UUID, uuid4
from typing import List, Optional

from core.config import Settings
from core.logging import get_logger
from core.exceptions import ValidationError
from models.jobs import (
    JobRecord,
    JobIteration,
    JobStatus,
    JobStep,
    JobCreateRequest,
    JobRevisionRequest,
    JobStatusResponse,
    JobResultResponse,
    JobListResponse,
    IterationSummary
)
from repositories.job_repository import JobRepository
from tasks.blog_tasks import generate_blog_task, retry_blog_task

logger = get_logger(__name__)


class JobService:
    """Service for managing blog generation jobs."""
    
    def __init__(self, settings: Settings, job_repo: JobRepository):
        """
        Initialize job service.
        
        Args:
            settings: Application settings
            job_repo: Job repository instance
        """
        self.settings = settings
        self.job_repo = job_repo
    
    def create_job(self, request: JobCreateRequest) -> JobStatusResponse:
        """
        Create a new blog generation job.
        
        Args:
            request: Job creation request
            
        Returns:
            Job status response with job ID
        """
        logger.info("Creating new job", context={"topic": request.topic})
        
        # Generate IDs
        task_id = uuid4()
        iteration_id = uuid4()
        
        # Prepare request data
        request_data = request.model_dump(exclude_none=True)
        
        # Submit Celery task
        task = generate_blog_task.apply_async(
            args=[
                None,  # job_id will be the Celery task ID
                str(task_id),
                str(iteration_id),
                request.topic,
                request_data,
                None,  # no parent for initial job
                False  # don't reuse context
            ]
        )
        
        job_id = task.id
        
        # Create job record
        job = JobRecord(
            job_id=job_id,
            task_id=task_id,
            topic=request.topic,
            original_request=request_data,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            iterations=[
                JobIteration(
                    iteration_id=iteration_id,
                    parent_iteration_id=None,
                    iteration_number=1,
                    user_overrides=request_data,
                    status=JobStatus.PENDING,
                    current_step=JobStep.QUEUED
                )
            ],
            current_iteration_id=iteration_id
        )
        
        # Save to repository
        self.job_repo.save_job(job)
        
        logger.info(
            "Job created",
            context={"job_id": job_id, "task_id": str(task_id)}
        )
        
        return self._build_status_response(job)
    
    def create_revision(self, request: JobRevisionRequest) -> JobStatusResponse:
        """
        Create a revision of an existing job.
        
        Args:
            request: Revision request
            
        Returns:
            Job status response for new iteration
        """
        logger.info(
            "Creating job revision",
            context={"task_id": str(request.task_id)}
        )
        
        # Get existing job
        job = self.job_repo.get_job_by_task_id(request.task_id)
        if not job:
            raise ValidationError(
                f"Job with task_id {request.task_id} not found",
                details={"task_id": str(request.task_id)}
            )
        
        # Get latest iteration as parent
        parent_iteration = job.latest_iteration
        if not parent_iteration:
            raise ValidationError(
                "No iterations found for job",
                details={"task_id": str(request.task_id)}
            )
        
        # Check if parent is completed
        if parent_iteration.status not in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CRASHED]:
            raise ValidationError(
                "Cannot create revision while previous iteration is still running",
                details={"current_status": parent_iteration.status}
            )
        
        # Generate new iteration ID
        iteration_id = uuid4()
        
        # Merge request data with original
        request_data = job.original_request.copy()
        if request.gen:
            request_data["gen"] = request.gen.model_dump(exclude_none=True)
        if request.brand:
            request_data["brand"] = request.brand.model_dump(exclude_none=True)
        if request.seo:
            request_data["seo"] = request.seo.model_dump(exclude_none=True)
        if request.outline:
            request_data["outline"] = request.outline
        
        # Submit Celery task
        task = generate_blog_task.apply_async(
            args=[
                job.job_id,
                str(job.task_id),
                str(iteration_id),
                job.topic,
                request_data,
                str(parent_iteration.iteration_id),
                True  # reuse context from parent
            ]
        )
        
        # Create new iteration
        new_iteration = JobIteration(
            iteration_id=iteration_id,
            parent_iteration_id=parent_iteration.iteration_id,
            iteration_number=len(job.iterations) + 1,
            user_overrides=request_data,
            user_comments=request.user_comments,
            status=JobStatus.PENDING,
            current_step=JobStep.QUEUED
        )
        
        job.iterations.append(new_iteration)
        job.current_iteration_id = iteration_id
        job.updated_at = datetime.utcnow()
        
        # Save updated job
        self.job_repo.save_job(job)
        
        logger.info(
            "Revision created",
            context={
                "job_id": job.job_id,
                "iteration_id": str(iteration_id),
                "iteration_number": new_iteration.iteration_number
            }
        )
        
        return self._build_status_response(job)
    
    def get_job_status(self, job_id: str) -> Optional[JobStatusResponse]:
        """
        Get job status.
        
        Args:
            job_id: Celery task ID
            
        Returns:
            Job status response or None if not found
        """
        job = self.job_repo.get_job(job_id)
        if not job:
            return None
        
        return self._build_status_response(job)
    
    def get_job_status_by_task_id(self, task_id: UUID) -> Optional[JobStatusResponse]:
        """
        Get job status by persistent task ID.
        
        Args:
            task_id: Persistent task ID
            
        Returns:
            Job status response or None if not found
        """
        job = self.job_repo.get_job_by_task_id(task_id)
        if not job:
            return None
        
        return self._build_status_response(job)
    
    def get_job_result(self, job_id: str) -> Optional[JobResultResponse]:
        """
        Get job result (only if completed).
        
        Args:
            job_id: Celery task ID
            
        Returns:
            Job result response or None if not found/not completed
        """
        job = self.job_repo.get_job(job_id)
        if not job:
            return None
        
        latest = job.latest_iteration
        if not latest or latest.status != JobStatus.COMPLETED:
            return None
        
        if not latest.html_content:
            return None
        
        return JobResultResponse(
            job_id=job.job_id,
            task_id=job.task_id,
            status=latest.status,
            iteration_number=latest.iteration_number,
            html_content=latest.html_content,
            generation_settings=latest.merged_generation_settings,
            brand_voice=latest.merged_brand_voice,
            seo_config=latest.merged_seo_config,
            usage_metadata=latest.usage_metadata or {},
            completed_at=latest.completed_at,
            blog_title=latest.context_bundle.blog_title if latest.context_bundle else None,
            coverage_topics=latest.context_bundle.coverage_topics if latest.context_bundle else [],
            coverage_keywords=latest.context_bundle.coverage_keywords if latest.context_bundle else [],
            seo_score=latest.seo_score
        )
    
    def get_iteration_result(self, task_id: UUID, iteration_id: UUID) -> Optional[JobResultResponse]:
        """
        Get result for a specific iteration.
        
        Args:
            task_id: Persistent task ID
            iteration_id: Specific iteration ID
            
        Returns:
            Job result response or None if not found/not completed
        """
        job = self.job_repo.get_job_by_task_id(task_id)
        if not job:
            return None
        
        # Find the specific iteration
        target_iteration = None
        for iteration in job.iterations:
            if iteration.iteration_id == iteration_id:
                target_iteration = iteration
                break
        
        if not target_iteration:
            return None
        
        if target_iteration.status != JobStatus.COMPLETED:
            return None
        
        if not target_iteration.html_content:
            return None
        
        return JobResultResponse(
            job_id=job.job_id,
            task_id=job.task_id,
            status=target_iteration.status,
            iteration_number=target_iteration.iteration_number,
            html_content=target_iteration.html_content,
            generation_settings=target_iteration.merged_generation_settings,
            brand_voice=target_iteration.merged_brand_voice,
            seo_config=target_iteration.merged_seo_config,
            usage_metadata=target_iteration.usage_metadata or {},
            completed_at=target_iteration.completed_at,
            blog_title=target_iteration.context_bundle.blog_title if target_iteration.context_bundle else None,
            coverage_topics=target_iteration.context_bundle.coverage_topics if target_iteration.context_bundle else [],
            coverage_keywords=target_iteration.context_bundle.coverage_keywords if target_iteration.context_bundle else [],
            seo_score=target_iteration.seo_score
        )
    
    def retry_job(self, job_id: str) -> JobStatusResponse:
        """
        Retry a failed job from the failed step.
        
        Args:
            job_id: Celery task ID
            
        Returns:
            Job status response
        """
        logger.info("Retrying job", context={"job_id": job_id})
        
        job = self.job_repo.get_job(job_id)
        if not job:
            raise ValidationError(
                f"Job {job_id} not found",
                details={"job_id": job_id}
            )
        
        latest = job.latest_iteration
        if not latest:
            raise ValidationError(
                "No iterations found for job",
                details={"job_id": job_id}
            )
        
        if latest.status not in [JobStatus.FAILED, JobStatus.CRASHED]:
            raise ValidationError(
                "Can only retry failed or crashed jobs",
                details={"current_status": latest.status}
            )
        
        # Submit retry task
        retry_blog_task.apply_async(
            args=[job_id, str(latest.iteration_id)]
        )
        
        # Update status
        latest.status = JobStatus.RETRYING
        self.job_repo.save_job(job)
        
        logger.info("Job retry initiated", context={"job_id": job_id})
        
        return self._build_status_response(job)
    
    def list_jobs(
        self,
        page: int = 1,
        page_size: int = 50,
        status_filter: Optional[JobStatus] = None
    ) -> JobListResponse:
        """
        List jobs with pagination.
        
        Args:
            page: Page number (1-indexed)
            page_size: Number of jobs per page
            status_filter: Optional status filter
            
        Returns:
            Job list response
        """
        print("job service is about ot list jobs")
        offset = (page - 1) * page_size
        jobs = self.job_repo.list_jobs(offset, page_size, status_filter)
        
        job_responses = [self._build_status_response(job) for job in jobs]
        
        return JobListResponse(
            jobs=job_responses,
            total=len(job_responses),
            page=page,
            page_size=page_size
        )
    
    def get_job_iterations(self, task_id: UUID) -> Optional[List[IterationSummary]]:
        """
        Get all iterations for a job.
        
        Args:
            task_id: Persistent task ID
            
        Returns:
            List of iteration summaries or None if job not found
        """
        job = self.job_repo.get_job_by_task_id(task_id)
        if not job:
            return None
        
        iterations = []
        for iteration in job.iterations:
            # Find job_id for this iteration (use current job_id for now)
            progress = self._calculate_progress(iteration.current_step, iteration.status)
            
            iterations.append(IterationSummary(
                iteration_id=iteration.iteration_id,
                iteration_number=iteration.iteration_number,
                status=iteration.status,
                current_step=iteration.current_step,
                job_id=job.job_id,
                started_at=iteration.started_at,
                completed_at=iteration.completed_at,
                error_message=iteration.error_message,
                progress_percentage=progress
            ))
        
        return iterations
    
    def _build_status_response(self, job: JobRecord) -> JobStatusResponse:
        """Build status response from job record."""
        latest = job.latest_iteration
        if not latest:
            return JobStatusResponse(
                job_id=job.job_id,
                task_id=job.task_id,
                status=JobStatus.PENDING,
                current_step=JobStep.QUEUED,
                iteration_number=0,
                created_at=job.created_at,
                topic=job.topic
            )
        
        # Calculate progress percentage
        progress = self._calculate_progress(latest.current_step, latest.status)
        
        # Get blog title if available
        blog_title = None
        if latest.context_bundle and latest.context_bundle.blog_title:
            blog_title = latest.context_bundle.blog_title
        
        return JobStatusResponse(
            job_id=job.job_id,
            task_id=job.task_id,
            status=latest.status,
            current_step=latest.current_step,
            iteration_number=latest.iteration_number,
            created_at=job.created_at,
            started_at=latest.started_at,
            completed_at=latest.completed_at,
            error_message=latest.error_message,
            failed_at_step=latest.failed_at_step,
            retry_count=latest.retry_count,
            progress_percentage=progress,
            topic=job.topic,
            blog_title=blog_title
        )
    
    def _calculate_progress(self, step: JobStep, status: JobStatus) -> int:
        """Calculate progress percentage based on current step."""
        if status == JobStatus.COMPLETED:
            return 100
        if status in [JobStatus.FAILED, JobStatus.CRASHED]:
            return 0
        
        step_progress = {
            JobStep.QUEUED: 5,
            JobStep.FETCHING_SERP: 20,
            JobStep.EXTRACTING_COVERAGE: 35,
            JobStep.INFERRING_SETTINGS: 45,
            JobStep.GENERATING_TITLE: 55,
            JobStep.BUILDING_PROMPT: 65,
            JobStep.GENERATING_CONTENT: 80,
            JobStep.SCORING_SEO: 95,
            JobStep.COMPLETED: 100
        }
        
        return step_progress.get(step, 0)
