"""
Celery tasks for blog generation.
Handles background processing with status tracking and error recovery.
"""
from datetime import datetime
from uuid import UUID, uuid4
from typing import Any, Dict, Optional

from celery import Task
from celery.exceptions import Retry

from pydantic import ValidationError as PydanticValidationError

from core.celery_app import celery_app
from core.config import load_settings
from core.logging import get_logger
from core.exceptions import SEOWriterException
from models.jobs import JobRecord, JobIteration, JobStatus, JobStep
from models.domain import GenerationSettings, BrandVoice, SEOConfig
from repositories.job_repository import JobRepository
from services.serp_service import SerpService
from services.llm_service import LLMService
from services.context_service import ContextService
from services.blog_service import BlogService
from services.seo_scoring_service import SEOScoringService
from utils.merge import merge_generation_settings, merge_brand_voice

settings = load_settings()
logger = get_logger(__name__)


class BlogGenerationTask(Task):
    """Base task class with shared setup."""
    
    def __init__(self):
        self._job_repo = None
        self._serp_service = None
        self._llm_service = None
        self._context_service = None
        self._blog_service = None
        self._seo_scoring_service = None
    
    @property
    def job_repo(self) -> JobRepository:
        if self._job_repo is None:
            self._job_repo = JobRepository(settings)
        return self._job_repo
    
    @property
    def serp_service(self) -> SerpService:
        if self._serp_service is None:
            self._serp_service = SerpService(settings)
        return self._serp_service
    
    @property
    def llm_service(self) -> LLMService:
        if self._llm_service is None:
            self._llm_service = LLMService(settings)
        return self._llm_service
    
    @property
    def context_service(self) -> ContextService:
        if self._context_service is None:
            self._context_service = ContextService(
                settings,
                self.serp_service,
                self.llm_service
            )
        return self._context_service
    
    @property
    def blog_service(self) -> BlogService:
        if self._blog_service is None:
            self._blog_service = BlogService(
                settings,
                self.context_service,
                self.llm_service
            )
        return self._blog_service
    
    @property
    def seo_scoring_service(self) -> SEOScoringService:
        if self._seo_scoring_service is None:
            self._seo_scoring_service = SEOScoringService()
        return self._seo_scoring_service

    def _fetch_context(self, iteration: JobIteration, topic: str, job: JobRecord):
        """Fetch context with step tracking."""
        iteration.current_step = JobStep.FETCHING_SERP
        self.job_repo.save_job(job)
        
        # Import here to avoid circular dependency
        import asyncio
        context = asyncio.run(self.context_service.prepare_context(topic))
        
        return context
    
    def _generate_content(
        self,
        context,
        gen_settings,
        brand_voice,
        seo_config,
        iteration: JobIteration,
        job: JobRecord
    ):
        """Generate content with step tracking."""
        from services.prompt_builder import build_seo_blog_prompt
        from utils.validators import validate_links
        
        # Prepare links
        internal_links = []
        external_links = []
        
        if seo_config.internal_links.toggles.use_from_provided:
            internal_links = [
                {"title": link.title, "url": str(link.url)}
                for link in seo_config.internal_links.provided
            ]
        
        if seo_config.external_links.toggles.use_from_provided:
            external_links = [
                {"title": link.title, "url": str(link.url)}
                for link in seo_config.external_links.provided
            ]
        
        internal_links = validate_links(internal_links, settings.MAX_INTERNAL_LINKS)
        external_links = validate_links(external_links, settings.MAX_EXTERNAL_LINKS)
        
        # Build prompt
        prompt = build_seo_blog_prompt(
            context_bundle=context,
            internal_links=internal_links,
            external_links=external_links,
            generation_settings=gen_settings,
            brand_voice=brand_voice,
            seo_config=seo_config
        )
        
        # Generate HTML
        html, usage = self.llm_service.generate_html_sync(prompt)
        
        return html, usage

@celery_app.task(
    bind=True,
    base=BlogGenerationTask,
    name="tasks.blog_tasks.generate_blog_task",
    max_retries=3,
    default_retry_delay=60
)
def generate_blog_task(
    self,
    job_id: str,
    task_id: str,
    iteration_id: str,
    topic: str,
    request_data: Dict[str, Any],
    parent_iteration_id: Optional[str] = None,
    reuse_context: bool = False
) -> Dict[str, Any]:
    """
    Generate blog content in background.
    
    Args:
        job_id: Celery task ID
        task_id: Persistent task ID
        iteration_id: Current iteration ID
        topic: Blog topic
        request_data: Request parameters
        parent_iteration_id: Parent iteration ID for revisions
        reuse_context: Whether to reuse context from parent
        
    Returns:
        Result dictionary with status and data
    """
    job_id = job_id or self.request.id 
    task_uuid = UUID(task_id)
    iteration_uuid = UUID(iteration_id)
    parent_uuid = UUID(parent_iteration_id) if parent_iteration_id else None
    
    logger.info(
        "Starting blog generation task",
        context={
            "job_id": job_id,
            "task_id": task_id,
            "iteration_id": iteration_id,
            "topic": topic
        }
    )
    
    # Get or create job record
    job = self.job_repo.get_job(job_id)
    if not job:
        job = JobRecord(
            job_id=job_id or self.request.id,
            task_id=task_uuid,
            topic=topic,
            original_request=request_data,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            iterations=[],
            current_iteration_id=iteration_uuid
        )
    
    # Create or get iteration
    iteration = None
    for it in job.iterations:
        if it.iteration_id == iteration_uuid:
            iteration = it
            break
    
    if not iteration:
        iteration = JobIteration(
            iteration_id=iteration_uuid,
            parent_iteration_id=parent_uuid,
            iteration_number=len(job.iterations) + 1,
            user_overrides=request_data,
            status=JobStatus.RUNNING,
            current_step=JobStep.QUEUED,
            started_at=datetime.utcnow()
        )
        job.iterations.append(iteration)
        job.current_iteration_id=iteration_uuid
    
    # Update status
    iteration.status = JobStatus.RUNNING
    iteration.started_at = datetime.utcnow()
    self.job_repo.save_job(job)
    
    try:
        # Step 1: Prepare context (or reuse from parent)
        try:
            if reuse_context and parent_uuid:
                iteration.current_step = JobStep.FETCHING_SERP
                self.job_repo.save_job(job)
                
                # Find parent iteration
                parent_iteration = None
                for it in job.iterations:
                    if it.iteration_id == parent_uuid:
                        parent_iteration = it
                        break
                
                if parent_iteration and parent_iteration.context_bundle:
                    logger.info("Reusing context from parent iteration")
                    context = parent_iteration.context_bundle
                else:
                    logger.warning("Parent context not found, fetching new context")
                    context = self._fetch_context(iteration, topic, job)
            else:
                context = self._fetch_context(iteration, topic, job)
            
            iteration.context_bundle = context
            self.job_repo.save_job(job)
        except Exception as e:
            logger.error(f"Failed at FETCHING_SERP: {str(e)}", exc_info=True)
            raise
        
        # Step 2: Merge settings
        try:
            iteration.current_step = JobStep.BUILDING_PROMPT
            self.job_repo.save_job(job)
            
            gen_override = GenerationSettings(**request_data.get("gen", {})) if request_data.get("gen") else None
            brand_override = BrandVoice(**request_data.get("brand", {})) if request_data.get("brand") else None
            seo_override = SEOConfig(**request_data.get("seo", {})) if request_data.get("seo") else None
            
            merged_gen = merge_generation_settings(gen_override, context.inferred_generation_settings)
            merged_brand = merge_brand_voice(brand_override, context.inferred_brand_voice)
            merged_seo = seo_override or SEOConfig()
            
            iteration.merged_generation_settings = merged_gen
            iteration.merged_brand_voice = merged_brand
            iteration.merged_seo_config = merged_seo
            self.job_repo.save_job(job)
        except PydanticValidationError as e:
            logger.error(f"Pydantic validation error at BUILDING_PROMPT: {str(e)}", exc_info=True)
            raise ValueError(f"Invalid settings data: {str(e)}") from e
        except Exception as e:
            logger.error(f"Failed at BUILDING_PROMPT: {str(e)}", exc_info=True)
            raise
        
        # Step 3: Generate content
        try:
            iteration.current_step = JobStep.GENERATING_CONTENT
            self.job_repo.save_job(job)
            
            html, usage = self._generate_content(
                context, merged_gen, merged_brand, merged_seo, iteration, job
            )
            
            iteration.html_content = html
            iteration.usage_metadata = usage
        except Exception as e:
            logger.error(f"Failed at GENERATING_CONTENT: {str(e)}", exc_info=True)
            raise
        
        # Step 4: Score SEO
        try:
            iteration.current_step = JobStep.SCORING_SEO
            self.job_repo.save_job(job)
            
            # Analyze SEO quality of generated HTML
            seo_score = self.seo_scoring_service.analyze_blog(
                html_content=html,
                url=f"https://example.com/{context.blog_title.lower().replace(' ', '-')}" if context.blog_title else None
            )
            
            iteration.seo_score = seo_score
            self.job_repo.save_job(job)
            
            logger.info(
                "SEO scoring completed",
                context={
                    "job_id": job_id,
                    "iteration_id": iteration_id,
                    "score": seo_score.get("overall_score", 0)
                }
            )
        except Exception as e:
            # Don't fail the job if SEO scoring fails, just log it
            logger.error(f"Failed at SCORING_SEO: {str(e)}", exc_info=True)
            iteration.seo_score = {"error": str(e), "overall_score": 0}
            self.job_repo.save_job(job)
        
        # Step 5: Complete
        iteration.current_step = JobStep.COMPLETED
        iteration.status = JobStatus.COMPLETED
        iteration.completed_at = datetime.utcnow()
        self.job_repo.save_job(job)
        
        logger.info(
            "Blog generation completed",
            context={"job_id": job_id, "iteration_id": iteration_id}
        )
        
        return {
            "status": "completed",
            "job_id": job_id,
            "task_id": task_id,
            "iteration_id": iteration_id
        }
        
    except (PydanticValidationError, ValueError) as e:
        # Handle validation errors separately - don't retry these
        logger.error(
            "Validation error in blog generation",
            context={
                "job_id": job_id,
                "iteration_id": iteration_id,
                "error": str(e),
                "step": iteration.current_step
            },
            exc_info=True
        )
        
        # Update iteration with error - mark as FAILED (not CRASHED)
        iteration.status = JobStatus.FAILED
        iteration.error_message = f"Validation error: {str(e)}"
        iteration.error_details = {
            "error_type": type(e).__name__,
            "error_message": str(e)
        }
        iteration.failed_at_step = iteration.current_step
        self.job_repo.save_job(job)
        
        # Don't retry validation errors
        raise
        
    except Exception as e:
        # Handle all other exceptions
        logger.error(
            "Blog generation failed",
            context={
                "job_id": job_id,
                "iteration_id": iteration_id,
                "error": str(e),
                "error_type": type(e).__name__,
                "step": iteration.current_step
            },
            exc_info=True
        )
        
        # Update iteration with error
        iteration.status = JobStatus.CRASHED
        iteration.error_message = str(e)
        iteration.error_details = {
            "error_type": type(e).__name__,
            "error_message": str(e)
        }
        iteration.failed_at_step = iteration.current_step
        
        # Retry if not exceeded max retries
        if iteration.retry_count < settings.MAX_RETRY_ATTEMPTS:
            iteration.retry_count += 1
            iteration.status = JobStatus.RETRYING
            self.job_repo.save_job(job)
            
            logger.info(
                f"Retrying task (attempt {iteration.retry_count}/{settings.MAX_RETRY_ATTEMPTS})",
                context={"job_id": job_id}
            )
            raise self.retry(exc=e, countdown=60 * iteration.retry_count)
        else:
            # Max retries exceeded, save as CRASHED
            self.job_repo.save_job(job)
        
        raise


@celery_app.task(
    bind=True,
    base=BlogGenerationTask,
    name="tasks.blog_tasks.retry_blog_task"
)
def retry_blog_task(
    self,
    job_id: str,
    iteration_id: str
) -> Dict[str, Any]:
    """
    Retry a failed blog generation task from the failed step.
    
    Args:
        job_id: Celery task ID
        iteration_id: Iteration ID to retry
        
    Returns:
        Result dictionary
    """
    logger.info(
        "Retrying blog generation",
        context={"job_id": job_id, "iteration_id": iteration_id}
    )
    
    job = self.job_repo.get_job(job_id)
    if not job:
        raise ValueError(f"Job {job_id} not found")
    
    # Find iteration
    iteration = None
    for it in job.iterations:
        if str(it.iteration_id) == iteration_id:
            iteration = it
            break
    
    if not iteration:
        raise ValueError(f"Iteration {iteration_id} not found")
    
    # Determine where to restart from
    failed_step = iteration.failed_at_step
    
    # Reset iteration status
    iteration.status = JobStatus.RUNNING
    iteration.error_message = None
    iteration.error_details = None
    self.job_repo.save_job(job)
    
    # Call main task with appropriate parameters
    return generate_blog_task.apply_async(
        args=[
            job_id,
            str(job.task_id),
            iteration_id,
            job.topic,
            iteration.user_overrides,
            str(iteration.parent_iteration_id) if iteration.parent_iteration_id else None,
            failed_step not in [JobStep.FETCHING_SERP, JobStep.EXTRACTING_COVERAGE]
        ]
    ).id
