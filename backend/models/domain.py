"""
Domain models for SEO Writer API.
Core business entities and value objects.
"""
from __future__ import annotations

from typing import List, Literal, Optional
from pydantic import BaseModel, Field, HttpUrl


# Type aliases for better readability
Tone = Literal["emotional", "neutral", "formal", "conversational", "persuasive"]
Voice = Literal["first_person", "second_person", "third_person"]
Style = Literal["conversational", "essay", "storytelling", "instructional", "motivational", "listicle"]
Readability = Literal["simple", "medium", "advanced"]
Intent = Literal["educate", "convert", "inspire", "inform"]
StylingFramework = Literal["bootstrap5", "tailwindcss"]


class LinkPolicyToggles(BaseModel):
    """Link selection policy toggles."""
    use_from_org: bool = True
    use_from_provided: bool = True
    allow_propose: bool = True


class LinkInput(BaseModel):
    """Link input with title and URL."""
    title: str
    url: HttpUrl


class LinkPolicyConfig(BaseModel):
    """Link policy configuration."""
    toggles: LinkPolicyToggles = Field(default_factory=LinkPolicyToggles)
    provided: List[LinkInput] = Field(
        default_factory=list, 
        description="User-provided links (title + URL)."
    )


class SEOConfig(BaseModel):
    """SEO configuration for content generation."""
    primary_keyword: Optional[str] = Field(None, description="Main keyword to target.")
    secondary_keywords: List[str] = Field(
        default_factory=list, 
        description="Related keywords/variants."
    )
    keyword_density: Optional[float] = Field(
        default=None, 
        ge=0, 
        le=10,
        description="Target keyword density in percent (e.g., 1.5 for 1.5%). If None, let AI decide."
    )
    include_faq: bool = True
    styling_framework: StylingFramework = "tailwindcss"
    internal_links: LinkPolicyConfig = Field(
        default_factory=LinkPolicyConfig,
        description="Internal linking policy and user-provided links (title+URL).",
    )
    external_links: LinkPolicyConfig = Field(
        default_factory=LinkPolicyConfig,
        description="External linking policy and allowlist (title+URL).",
    )


class BrandVoice(BaseModel):
    """Brand voice configuration."""
    persona: Optional[str] = Field(None, description="e.g., 'Startup Founder', 'Tech Blogger'.")
    audience: Optional[str] = Field(None, description="e.g., 'Developers', 'Marketers', 'Beginners'.")
    voice_guidelines: Optional[str] = Field(None, description="Freeform do's and don'ts for brand voice.")
    banned_phrases: List[str] = Field(default_factory=list)
    preferred_phrases: List[str] = Field(default_factory=list)


class GenerationSettings(BaseModel):
    """Content generation settings."""
    tone: Tone = "conversational"
    voice: Voice = "second_person"
    style: Style = "instructional"
    readability: Readability = "medium"
    intent: Intent = "educate"
    length_words: Optional[int] = Field(
        default=None, 
        ge=100,
        description="Desired article length in words (e.g., 500, 1500). If omitted, AI can choose."
    )


class SerpResult(BaseModel):
    """SERP result from search engine."""
    rank: int
    title: str
    url: HttpUrl
    snippet: Optional[str] = None
    displayed_link: Optional[str] = None


class ContextBundle(BaseModel):
    """Context bundle containing all information for blog generation."""
    # Input
    query: str
    query_type: Literal["keyword", "topic"]
    
    # Raw SERP
    results: List[SerpResult] = Field(default_factory=list)
    
    # Output — global
    blog_title: Optional[str] = None
    coverage_topics: List[str] = Field(default_factory=list)
    coverage_keywords: List[str] = Field(default_factory=list)
    
    # Inferred settings
    inferred_generation_settings: Optional[GenerationSettings] = None
    inferred_brand_voice: Optional[BrandVoice] = None
    inferred_engagement_techniques: List[str] = Field(default_factory=list)
    
    # Optional helpers
    external_link_candidates: List[dict] = Field(default_factory=list)
