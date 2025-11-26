"""
Request models for SEO Writer API.
Defines the structure of incoming API requests.
"""
from __future__ import annotations

from typing import List, Literal, Optional
from uuid import UUID
from pydantic import BaseModel, Field, HttpUrl

from models.domain import GenerationSettings, BrandVoice, SEOConfig


class IterationInfo(BaseModel):
    """Iteration information for tracking revisions."""
    task_id: Optional[UUID] = Field(
        None, 
        description="Task ID (persists across iterations). Provide for revisions."
    )
    parent_iteration_id: Optional[UUID] = Field(
        None, 
        description="Link to a previous iteration if revising."
    )
    kind: Optional[Literal["new", "revision"]] = Field(
        None, 
        description="If omitted, server infers: 'revision' if task_id/parent provided, else 'new'."
    )
    user_comments: List[str] = Field(
        default_factory=list, 
        description="Per-iteration comments."
    )


class GenerateRequest(BaseModel):
    """Request model for blog generation endpoint."""
    
    # Core doc inputs (flat)
    topic: str = Field(..., description="Topic or working title.")
    brief: Optional[str] = Field(None, description="Creative brief/background.")
    references: Optional[List[HttpUrl]] = Field(None, description="Research links (optional).")
    
    # Style & SEO (optional with sane defaults applied server-side)
    gen: Optional[GenerationSettings] = Field(None)
    brand: Optional[BrandVoice] = Field(None)
    seo: Optional[SEOConfig] = Field(None)
    
    # Optional outline — AI may infer if None
    outline: Optional[str] = Field(None)
    
    # Iteration control — all optional; server infers
    iteration: Optional[IterationInfo] = Field(None)
