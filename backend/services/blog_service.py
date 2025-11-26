"""
Blog Service for orchestrating blog generation.
Combines context, settings, and LLM to generate SEO-optimized blogs.
"""
from typing import Any, Dict, List, Tuple

from core.config import Settings
from core.logging import get_logger
from models.domain import ContextBundle, GenerationSettings, BrandVoice, SEOConfig, LinkInput
from models.requests import GenerateRequest
from services.context_service import ContextService
from services.llm_service import LLMService
from services.prompt_builder import build_seo_blog_prompt
from utils.merge import merge_generation_settings, merge_brand_voice
from utils.validators import validate_links

logger = get_logger(__name__)


class BlogService:
    """Service for generating SEO-optimized blog content."""
    
    def __init__(
        self,
        settings: Settings,
        context_service: ContextService,
        llm_service: LLMService
    ):
        """
        Initialize blog service.
        
        Args:
            settings: Application settings
            context_service: Context service instance
            llm_service: LLM service instance
        """
        self.settings = settings
        self.context_service = context_service
        self.llm_service = llm_service
    
    async def generate_blog(self, request: GenerateRequest) -> Tuple[str, Dict[str, Any]]:
        """
        Generate SEO-optimized blog from request.
        
        Args:
            request: Blog generation request
            
        Returns:
            Tuple of (html_content, metadata)
        """
        logger.info("Starting blog generation", context={"topic": request.topic})
        
        # Step 1: Prepare context
        context = await self.context_service.prepare_context(request.topic)
        
        # Step 2: Merge settings
        generation_settings = merge_generation_settings(
            override=request.gen,
            base=context.inferred_generation_settings
        )
        
        brand_voice = merge_brand_voice(
            override=request.brand,
            base=context.inferred_brand_voice
        )
        
        seo_config = request.seo or SEOConfig()
        
        # Step 3: Prepare links
        internal_links = self._prepare_links(seo_config.internal_links, "internal")
        external_links = self._prepare_links(seo_config.external_links, "external")
        
        # Step 4: Build prompt
        prompt = build_seo_blog_prompt(
            context_bundle=context,
            internal_links=internal_links,
            external_links=external_links,
            generation_settings=generation_settings,
            brand_voice=brand_voice,
            seo_config=seo_config,
        )
        
        logger.debug("Prompt built", context={"length": len(prompt)})
        
        # Step 5: Generate HTML
        html, meta = self.llm_service.generate_html_sync(prompt)
        
        logger.info(
            "Blog generated successfully",
            context={"html_length": len(html), "model": meta.get("model")}
        )
        
        return html, meta
    
    def _prepare_links(
        self,
        link_config,
        link_type: str
    ) -> List[Dict[str, str]]:
        """
        Prepare links based on policy configuration.
        
        Args:
            link_config: Link policy configuration
            link_type: Type of links ('internal' or 'external')
            
        Returns:
            List of link dictionaries
        """
        links: List[Dict[str, str]] = []
        
        # Get from org (placeholder - would fetch from database)
        if link_config.toggles.use_from_org:
            org_links = self._get_org_links(link_type)
            links.extend(org_links)
        
        # Get from provided
        if link_config.toggles.use_from_provided:
            provided = [
                {"title": link.title, "url": str(link.url)}
                for link in link_config.provided
            ]
            links.extend(provided)
        
        # Validate and deduplicate
        max_count = (
            self.settings.MAX_INTERNAL_LINKS
            if link_type == "internal"
            else self.settings.MAX_EXTERNAL_LINKS
        )
        
        return validate_links(links, max_count)
    
    def _get_org_links(self, link_type: str) -> List[Dict[str, str]]:
        """
        Get organizational links from database/config.
        
        Args:
            link_type: Type of links to fetch
            
        Returns:
            List of organizational links
            
        Note:
            This is a placeholder. In production, this would fetch from a database.
        """
        # TODO: Implement database lookup
        return []
