"""
Response models for SEO Writer API.
Defines the structure of API responses.
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, HttpUrl


class MetaOut(BaseModel):
    """Metadata output for generated content."""
    title: Optional[str] = None
    description: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)
    slug: Optional[str] = None


class LinkSuggestion(BaseModel):
    """Link suggestion with metadata."""
    anchor: str
    url: HttpUrl
    rel: Optional[Literal["nofollow", "sponsored", "ugc"]] = None
    source: Literal["user", "proposed"] = "user"


class SectionOut(BaseModel):
    """Section output for generated content."""
    heading: str
    slug: str
    markdown: Optional[str] = None
    html: Optional[str] = None
    callouts: List[Dict[str, Any]] = Field(default_factory=list)


class FAQItem(BaseModel):
    """FAQ item with question and answer."""
    question: str
    answer: str


class JSONLDOut(BaseModel):
    """JSON-LD structured data output."""
    faqpage: Optional[Dict[str, Any]] = None
    article: Optional[Dict[str, Any]] = None


class ProposalRequests(BaseModel):
    """Proposal requests for user input."""
    need_internal_links: bool = False
    need_external_links: bool = False
    notes: List[str] = Field(default_factory=list)


class GenerateResponse(BaseModel):
    """Response model for blog generation endpoint."""
    request_id: UUID
    received_at: datetime
    
    # Core outputs
    blog: str
    usage: Dict[str, Any]
    
    # Metadata
    meta: Optional[MetaOut] = None
    
    # Proposals / follow-ups needed from user
    proposals: ProposalRequests = Field(default_factory=ProposalRequests)


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    version: str
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    message: str
    details: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime
