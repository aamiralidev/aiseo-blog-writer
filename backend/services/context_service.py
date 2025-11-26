"""
Context Service for preparing blog generation context.
Orchestrates SERP fetching, coverage extraction, and settings inference.
"""
import json
from typing import List, Tuple
import asyncio

from core.config import Settings
from core.exceptions import LLMError, ParsingError
from core.logging import get_logger
from models.domain import ContextBundle, SerpResult, GenerationSettings, BrandVoice
from services.serp_service import SerpService
from services.llm_service import LLMService
from utils.validators import classify_query, sanitize_list

logger = get_logger(__name__)


class ContextService:
    """Service for preparing context bundles for blog generation."""
    
    LLM_SYSTEM_PROMPT = (
        "You are a senior content strategist. Work ONLY from the blog topic/keyword "
        "and SERP snippets provided."
    )
    
    def __init__(self, settings: Settings, serp_service: SerpService, llm_service: LLMService):
        """
        Initialize context service.
        
        Args:
            settings: Application settings
            serp_service: SERP service instance
            llm_service: LLM service instance
        """
        self.settings = settings
        self.serp_service = serp_service
        self.llm_service = llm_service
    
    async def prepare_context(
        self,
        topic: str,
        hl: str | None = None,
        gl: str | None = None
    ) -> ContextBundle:
        """
        Prepare complete context bundle for blog generation.
        
        Steps:
          1) Classify query (keyword vs topic/title)
          2) Fetch SERP results
          3) Extract coverage (topics & keywords) from SERP
          4) Generate blog title if keyword
          5) Infer generation settings and brand voice
          
        Args:
            topic: Blog topic or keyword
            hl: Language hint
            gl: Geo-location hint
            
        Returns:
            Complete context bundle
            
        Raises:
            Various exceptions from underlying services
        """
        logger.info("Preparing context bundle", context={"topic": topic})
        
        if not topic or not topic.strip():
            raise ValueError("Topic must be provided and non-empty")
        
        topic = topic.strip()
        query_type = classify_query(topic, self.settings.QUERY_KEYWORD_MAX_WORDS)
        
        logger.debug("Query classified", context={"type": query_type})
        
        # Step 1: Fetch SERP results
        results = await self.serp_service.fetch_results(
            query=topic,
            hl=hl,
            gl=gl
        )
        
        # Step 2: Extract coverage from SERP (run in parallel with title if keyword)
        coverage_task = self._extract_coverage(results)
        
        # Step 3: Generate title if keyword
        if query_type == "keyword":
            title_task = self._generate_title(topic, results)
            coverage_topics, coverage_keywords = await coverage_task
            blog_title = await title_task
        else:
            coverage_topics, coverage_keywords = await coverage_task
            blog_title = topic
        
        # Step 4: Infer settings (depends on coverage)
        inferred_gen, inferred_voice, engagement = await self._infer_settings(
            query=topic,
            results=results,
            coverage_topics=coverage_topics,
            coverage_keywords=coverage_keywords
        )
        
        # Step 5: Build link candidates
        link_candidates = [
            {"title": r.title, "url": str(r.url)}
            for r in results[:8]
        ]
        
        bundle = ContextBundle(
            query=topic,
            query_type=query_type,
            results=results,
            blog_title=blog_title,
            coverage_topics=coverage_topics,
            coverage_keywords=coverage_keywords,
            inferred_generation_settings=inferred_gen,
            inferred_brand_voice=inferred_voice,
            inferred_engagement_techniques=engagement,
            external_link_candidates=link_candidates,
        )
        
        logger.info(
            "Context bundle prepared successfully",
            context={
                "query_type": query_type,
                "serp_count": len(results),
                "topics_count": len(coverage_topics),
                "keywords_count": len(coverage_keywords)
            }
        )
        
        return bundle
    
    async def _generate_title(self, query: str, results: List[SerpResult]) -> str:
        """
        Generate blog title from keyword and SERP snippets.
        
        Args:
            query: Keyword query
            results: SERP results
            
        Returns:
            Generated blog title
        """
        logger.debug("Generating blog title from keyword")
        
        joined_snips = "\n".join([
            f"- {r.title}: {r.snippet or ''}"
            for r in results[:10]
        ])
        
        user_prompt = (
            "The user provided a KEYWORD (not a full title). Propose ONE sharp, human-friendly blog title "
            "that targets search intent and differentiates from competitors. Keep it 60–70 characters if natural.\n\n"
            f"KEYWORD: {query}\nSERP SNIPPETS:\n{joined_snips}\n\n"
            "Return JUST the title text, no quotes, no markdown."
        )
        
        try:
            title = await self.llm_service.generate_completion(
                system=self.LLM_SYSTEM_PROMPT,
                user=user_prompt,
                temperature=self.settings.LLM_TEMP_TITLE
            )
            return title.strip('"').strip()
        except Exception as e:
            logger.warning(
                "Failed to generate title, using fallback",
                context={"error": str(e)}
            )
            return query.title()
    
    async def _extract_coverage(
        self,
        results: List[SerpResult]
    ) -> Tuple[List[str], List[str]]:
        """
        Extract coverage topics and keywords from SERP snippets.
        
        Args:
            results: SERP results
            
        Returns:
            Tuple of (topics, keywords)
        """
        logger.debug("Extracting coverage from SERP snippets")
        
        schema = {
            "type": "object",
            "properties": {
                "coverage_topics": {"type": "array", "items": {"type": "string"}},
                "coverage_keywords": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["coverage_topics", "coverage_keywords"]
        }
        
        bullets = [
            f"- {r.title} — {r.snippet or ''}".strip()
            for r in results[:15]
        ]
        corpus = "\n".join(bullets)
        
        user_prompt = (
            "From the SERP snippets below, extract a coverage checklist:\n"
            "1) coverage_topics: 6–12 specific subtopics to cover (no duplicates, avoid brand names unless essential)\n"
            "2) coverage_keywords: 12–25 high-intent keyphrases (no stuffing)\n"
            "Return STRICT JSON per the schema.\n\n"
            f"SCHEMA:\n{json.dumps(schema)}\n\nSNIPPETS:\n{corpus}"
        )
        
        try:
            parsed = await self.llm_service.generate_structured(
                system=self.LLM_SYSTEM_PROMPT,
                user=user_prompt,
                temperature=self.settings.LLM_TEMP_COVERAGE
            )
            
            topics = sanitize_list(
                parsed.get("coverage_topics"),
                max_count=self.settings.MAX_COVERAGE_TOPICS
            )
            keywords = sanitize_list(
                [k.lower() for k in (parsed.get("coverage_keywords") or [])],
                max_count=self.settings.MAX_COVERAGE_KEYWORDS
            )
            
            logger.debug(
                "Coverage extracted",
                context={"topics": len(topics), "keywords": len(keywords)}
            )
            
            return topics, keywords
            
        except Exception as e:
            logger.warning(
                "Failed to extract coverage, returning empty lists",
                context={"error": str(e)}
            )
            return [], []
    
    async def _infer_settings(
        self,
        query: str,
        results: List[SerpResult],
        coverage_topics: List[str],
        coverage_keywords: List[str]
    ) -> Tuple[GenerationSettings, BrandVoice, List[str]]:
        """
        Infer generation settings and brand voice from context.
        
        Args:
            query: Original query
            results: SERP results
            coverage_topics: Extracted topics
            coverage_keywords: Extracted keywords
            
        Returns:
            Tuple of (generation_settings, brand_voice, engagement_techniques)
        """
        logger.debug("Inferring generation settings and brand voice")
        
        schema = {
            "type": "object",
            "properties": {
                "generation_settings": {
                    "type": "object",
                    "properties": {
                        "tone": {"type": "string"},
                        "voice": {"type": "string"},
                        "style": {"type": "string"},
                        "readability": {"type": "string"},
                        "intent": {"type": "string"}
                    },
                    "required": ["tone", "voice", "style", "readability", "intent"]
                },
                "brand_voice": {
                    "type": "object",
                    "properties": {
                        "persona": {"type": "string"},
                        "audience": {"type": "string"},
                        "voice_guidelines": {"type": "string"},
                        "preferred_phrases": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["persona", "audience"]
                },
                "engagement_techniques": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["generation_settings", "brand_voice"]
        }
        
        joined_snips = "\n".join([
            f"- {r.title}: {r.snippet or ''}"
            for r in results[:10]
        ])
        
        user_prompt = f"""You are an expert english writer and writing analyst. You are provided with SerpAPI results, a blog title that we want to write, and some keywords and topics that we may cover. Given this information, your job is to analyze the content given and propose suitable writing style and brand voice so that it can be helpful for blog writing later. 

####### Please follow the following json schema for your response. 
{json.dumps(schema)}

####### Here are the allowed values for writing style. 
- Tone: Literal["emotional", "neutral", "formal", "conversational", "persuasive"]
- Voice: Literal["first_person", "second_person", "third_person"]
- Style: ["conversational", "essay", "storytelling", "instructional", "motivational", "listicle"]
- Readability: ["simple", "medium", "advanced"]
- Intent: ["educate", "convert", "inspire", "inform"]

###### Here are some examples for brand voice
- Persona: ["Startup Leader", "Tech Blogger"]
- Audience: ["GenAI Engineers", "Linux Users"]

###### Here are some examples of engagement techniques
- hooks: start with a relatable question or bold statement
- micro-stories: use mini anecdotes to illustrate points
- rhetorical questions: invite mental participation
- analogies/metaphors: simplify complex topics
- callouts/asides: add flavor and emphasis, like "here is the part that most people get wrong"

#### Here are the SerpAPI Results and Other Details
TOPIC/KEYWORD: {query}

SERP SNIPPETS (top):
{joined_snips}

EXTRACTED COVERAGE TOPICS:
{chr(10).join(coverage_topics)}

EXTRACTED COVERAGE KEYWORDS:
{", ".join(coverage_keywords)}

#### Your job starts now."""
        
        try:
            parsed = await self.llm_service.generate_structured(
                system="You are a senior content strategist.",
                user=user_prompt,
                temperature=self.settings.LLM_TEMP_SETTINGS
            )
            
            gen_data = parsed.get("generation_settings") or {}
            voice_data = parsed.get("brand_voice") or {}
            engagement = sanitize_list(parsed.get("engagement_techniques"))
            
            gen = GenerationSettings(**gen_data)
            voice = BrandVoice(**voice_data)
            
            logger.debug("Settings inferred successfully")
            
            return gen, voice, engagement
            
        except Exception as e:
            logger.warning(
                "Failed to infer settings, using defaults",
                context={"error": str(e)}
            )
            return GenerationSettings(), BrandVoice(), []
