"""
Job repository for storing and retrieving job records.
Uses Redis for fast access and persistence.
"""
import json
from typing import List, Optional
from datetime import datetime
from uuid import UUID
import redis

from core.config import Settings
from core.logging import get_logger
from models.jobs import JobRecord, JobIteration, JobStatus

logger = get_logger(__name__)


class JobRepository:
    """Repository for job persistence using Redis."""
    
    def __init__(self, settings: Settings):
        """
        Initialize job repository.
        
        Args:
            settings: Application settings
        """
        self.settings = settings
        self.redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            decode_responses=True
        )
        self.ttl = settings.JOB_RESULT_TTL
    
    def _job_key(self, job_id: str) -> str:
        """Generate Redis key for job."""
        return f"job:{job_id}"
    
    def _task_index_key(self, task_id: UUID) -> str:
        """Generate Redis key for task ID index."""
        return f"task_index:{str(task_id)}"
    
    def _jobs_list_key(self) -> str:
        """Generate Redis key for jobs list."""
        return "jobs:list"
    
    def save_job(self, job: JobRecord) -> None:
        """
        Save job record to Redis.
        
        Args:
            job: Job record to save
        """
        try:
            job_key = self._job_key(job.job_id)
            task_index_key = self._task_index_key(job.task_id)
            
            # Update timestamp
            job.updated_at = datetime.utcnow()
            
            # Serialize job
            job_data = job.model_dump_json()
            
            # Save job data
            self.redis_client.setex(job_key, self.ttl, job_data)
            
            # Save task ID index
            self.redis_client.setex(task_index_key, self.ttl, job.job_id)
            
            # Add to jobs list (sorted set by creation time)
            self.redis_client.zadd(
                self._jobs_list_key(),
                {job.job_id: job.created_at.timestamp()}
            )
            
            logger.debug(
                "Job saved",
                context={"job_id": job.job_id, "task_id": str(job.task_id)}
            )
        except Exception as e:
            logger.error(
                "Failed to save job",
                context={"job_id": job.job_id, "error": str(e)},
                exc_info=True
            )
            raise
    
    def get_job(self, job_id: str) -> Optional[JobRecord]:
        """
        Get job record by job ID.
        
        Args:
            job_id: Celery task ID
            
        Returns:
            Job record or None if not found
        """
        try:
            job_key = self._job_key(job_id)
            job_data = self.redis_client.get(job_key)
            
            if not job_data:
                return None
            
            return JobRecord.model_validate_json(job_data)
        except Exception as e:
            logger.error(
                "Failed to get job",
                context={"job_id": job_id, "error": str(e)},
                exc_info=True
            )
            return None
    
    def get_job_by_task_id(self, task_id: UUID) -> Optional[JobRecord]:
        """
        Get job record by persistent task ID.
        
        Args:
            task_id: Persistent task ID
            
        Returns:
            Job record or None if not found
        """
        try:
            task_index_key = self._task_index_key(task_id)
            job_id = self.redis_client.get(task_index_key)
            
            if not job_id:
                return None
            
            return self.get_job(job_id)
        except Exception as e:
            logger.error(
                "Failed to get job by task ID",
                context={"task_id": str(task_id), "error": str(e)},
                exc_info=True
            )
            return None
    
    def list_jobs(
        self,
        offset: int = 0,
        limit: int = 50,
        status_filter: Optional[JobStatus] = None
    ) -> List[JobRecord]:
        """
        List jobs with pagination.
        
        Args:
            offset: Offset for pagination
            limit: Limit for pagination
            status_filter: Optional status filter
            
        Returns:
            List of job records
        """
        try:
            print("trying to list jobs from redis")
            # Get job IDs from sorted set (newest first)
            job_ids = self.redis_client.zrevrange(
                self._jobs_list_key(),
                offset,
                offset + limit - 1
            )
            
            jobs = []
            for job_id in job_ids:
                job = self.get_job(job_id)
                if job:
                    if status_filter is None or job.status == status_filter:
                        jobs.append(job)
            
            return jobs
        except Exception as e:
            logger.error(
                "Failed to list jobs",
                context={"error": str(e)},
                exc_info=True
            )
            return []
    
    def delete_job(self, job_id: str) -> bool:
        """
        Delete job record.
        
        Args:
            job_id: Celery task ID
            
        Returns:
            True if deleted, False otherwise
        """
        try:
            job = self.get_job(job_id)
            if not job:
                return False
            
            job_key = self._job_key(job_id)
            task_index_key = self._task_index_key(job.task_id)
            
            # Delete job data
            self.redis_client.delete(job_key)
            
            # Delete task index
            self.redis_client.delete(task_index_key)
            
            # Remove from jobs list
            self.redis_client.zrem(self._jobs_list_key(), job_id)
            
            logger.info(
                "Job deleted",
                context={"job_id": job_id}
            )
            return True
        except Exception as e:
            logger.error(
                "Failed to delete job",
                context={"job_id": job_id, "error": str(e)},
                exc_info=True
            )
            return False
    
    def update_iteration(
        self,
        job_id: str,
        iteration_id: UUID,
        updates: dict
    ) -> bool:
        """
        Update specific iteration in job record.
        
        Args:
            job_id: Celery task ID
            iteration_id: Iteration ID to update
            updates: Dictionary of fields to update
            
        Returns:
            True if updated, False otherwise
        """
        try:
            job = self.get_job(job_id)
            if not job:
                return False
            
            # Find and update iteration
            for iteration in job.iterations:
                if iteration.iteration_id == iteration_id:
                    for key, value in updates.items():
                        if hasattr(iteration, key):
                            setattr(iteration, key, value)
                    break
            
            # Save updated job
            self.save_job(job)
            return True
        except Exception as e:
            logger.error(
                "Failed to update iteration",
                context={
                    "job_id": job_id,
                    "iteration_id": str(iteration_id),
                    "error": str(e)
                },
                exc_info=True
            )
            return False
