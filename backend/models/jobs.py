"""
Job models for background task management.
Tracks job status, results, and iterations.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from datetime import datetime
from enum import Enum
from uuid import UUID
from pydantic import BaseModel, Field

from models.domain import GenerationSettings, BrandVoice, SEOConfig, ContextBundle


class JobStatus(str, Enum):
    """Job status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CRASHED = "crashed"
    RETRYING = "retrying"


class JobStep(str, Enum):
    """Job execution steps for tracking progress."""
    QUEUED = "queued"
    FETCHING_SERP = "fetching_serp"
    EXTRACTING_COVERAGE = "extracting_coverage"
    INFERRING_SETTINGS = "inferring_settings"
    GENERATING_TITLE = "generating_title"
    BUILDING_PROMPT = "building_prompt"
    GENERATING_CONTENT = "generating_content"
    SCORING_SEO = "scoring_seo"
    COMPLETED = "completed"
    FAILED = "failed"


class JobIteration(BaseModel):
    """Single iteration of a job (original or revision)."""
    iteration_id: UUID
    parent_iteration_id: Optional[UUID] = None
    iteration_number: int = 1
    
    # User inputs for this iteration
    user_overrides: Dict[str, Any] = Field(default_factory=dict)
    user_comments: List[str] = Field(default_factory=list)
    
    # Execution tracking
    status: JobStatus = JobStatus.PENDING
    current_step: JobStep = JobStep.QUEUED
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Cached intermediate results (reusable for revisions)
    context_bundle: Optional[ContextBundle] = None
    merged_generation_settings: Optional[GenerationSettings] = None
    merged_brand_voice: Optional[BrandVoice] = None
    merged_seo_config: Optional[SEOConfig] = None
    
    # Final output
    html_content: Optional[str] = None
    usage_metadata: Optional[Dict[str, Any]] = None
    
    # SEO scoring results
    seo_score: Optional[Dict[str, Any]] = None
    
    # Error tracking
    error_message: Optional[str] = None
    error_details: Optional[Dict[str, Any]] = None
    failed_at_step: Optional[JobStep] = None
    retry_count: int = 0


class JobRecord(BaseModel):
    """Complete job record with all iterations."""
    job_id: str  # Celery task ID
    task_id: UUID  # Persistent task ID across iterations
    
    # Original request
    topic: str
    original_request: Dict[str, Any]
    
    # Iterations (original + revisions)
    iterations: List[JobIteration] = Field(default_factory=list)
    current_iteration_id: Optional[UUID] = None
    
    # Overall job tracking
    created_at: datetime
    updated_at: datetime
    
    @property
    def current_iteration(self) -> Optional[JobIteration]:
        """Get the current active iteration."""
        if not self.current_iteration_id:
            return None
        for iteration in self.iterations:
            if iteration.iteration_id == self.current_iteration_id:
                return iteration
        return None
    
    @property
    def latest_iteration(self) -> Optional[JobIteration]:
        """Get the most recent iteration."""
        return self.iterations[-1] if self.iterations else None
    
    @property
    def status(self) -> JobStatus:
        """Get current job status from latest iteration."""
        latest = self.latest_iteration
        return latest.status if latest else JobStatus.PENDING


class JobCreateRequest(BaseModel):
    """Request to create a new job."""
    topic: str
    brief: Optional[str] = None
    references: Optional[List[str]] = None
    gen: Optional[GenerationSettings] = None
    brand: Optional[BrandVoice] = None
    seo: Optional[SEOConfig] = None
    outline: Optional[str] = None


class JobRevisionRequest(BaseModel):
    """Request to create a revision of an existing job."""
    task_id: UUID
    user_comments: List[str] = Field(default_factory=list)
    
    # Override settings for revision
    gen: Optional[GenerationSettings] = None
    brand: Optional[BrandVoice] = None
    seo: Optional[SEOConfig] = None
    outline: Optional[str] = None


class IterationSummary(BaseModel):
    """Summary of a single iteration."""
    iteration_id: UUID
    iteration_number: int
    status: JobStatus
    current_step: JobStep
    job_id: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    progress_percentage: Optional[int] = None


class JobStatusResponse(BaseModel):
    """Response for job status check."""
    job_id: str
    task_id: UUID
    status: JobStatus
    current_step: JobStep
    iteration_number: int
    
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    error_message: Optional[str] = None
    failed_at_step: Optional[JobStep] = None
    retry_count: int = 0
    
    # Progress indicator
    progress_percentage: Optional[int] = None
    
    # Additional context
    topic: Optional[str] = None
    blog_title: Optional[str] = None


class JobResultResponse(BaseModel):
    """Response for completed job result."""
    job_id: str
    task_id: UUID
    status: JobStatus
    iteration_number: int
    
    # Content
    html_content: str
    
    # Settings used
    generation_settings: GenerationSettings
    brand_voice: BrandVoice
    seo_config: SEOConfig
    
    # Metadata
    usage_metadata: Dict[str, Any]
    completed_at: datetime
    
    # Context info
    blog_title: Optional[str] = None
    coverage_topics: List[str] = Field(default_factory=list)
    coverage_keywords: List[str] = Field(default_factory=list)
    
    # SEO scoring
    seo_score: Optional[Dict[str, Any]] = None


class JobListResponse(BaseModel):
    """Response for listing jobs."""
    jobs: List[JobStatusResponse]
    total: int
    page: int
    page_size: int
