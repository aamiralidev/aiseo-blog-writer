"""
LLM Service for interacting with language models.
Provides abstraction over different LLM providers with error handling.
"""
from typing import Any, Dict, Tuple
from openai import AsyncOpenAI, OpenAI
import asyncio

from core.config import Settings
from core.exceptions import LLMError, ParsingError
from core.logging import get_logger
from utils.validators import safe_json_parse

logger = get_logger(__name__)


class LLMService:
    """Service for interacting with LLM providers."""
    
    def __init__(self, settings: Settings):
        """
        Initialize LLM service.
        
        Args:
            settings: Application settings
        """
        self.settings = settings
        self.provider = settings.LLM_PROVIDER
        self.model = settings.LLM_MODEL
        self.openai_model = settings.OPENAI_MODEL
        
        # Initialize clients
        try:
            self.async_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.sync_client = OpenAI(api_key=settings.OPENAI_API_KEY)
            logger.info(
                "LLM service initialized",
                context={"provider": self.provider, "model": self.model}
            )
        except Exception as e:
            logger.error("Failed to initialize LLM client", exc_info=True)
            raise LLMError(f"Failed to initialize LLM client: {str(e)}") from e
    
    async def generate_completion(
        self,
        system: str,
        user: str,
        temperature: float = 0.2,
        model: str | None = None
    ) -> str:
        """
        Generate a text completion.
        
        Args:
            system: System message
            user: User message
            temperature: Sampling temperature
            model: Model to use (defaults to openai_model)
            
        Returns:
            Generated text
            
        Raises:
            LLMError: If generation fails
        """
        model = model or self.openai_model
        
        try:
            logger.debug(
                "Generating completion",
                context={"model": model, "temperature": temperature}
            )
            
            response = await self.async_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ],
                # temperature=temperature,
            )
            
            content = response.choices[0].message.content
            if not content:
                raise LLMError("LLM returned empty response")
            
            logger.debug("Completion generated successfully")
            return content.strip()
            
        except Exception as e:
            logger.error(
                "Failed to generate completion",
                context={"model": model, "error": str(e)},
                exc_info=True
            )
            raise LLMError(
                f"Failed to generate completion: {str(e)}",
                details={"model": model, "provider": self.provider}
            ) from e
    
    async def generate_structured(
        self,
        system: str,
        user: str,
        temperature: float = 0.2,
        model: str | None = None
    ) -> Dict[str, Any]:
        """
        Generate structured JSON output.
        
        Args:
            system: System message
            user: User message
            temperature: Sampling temperature
            model: Model to use (defaults to openai_model)
            
        Returns:
            Parsed JSON dictionary
            
        Raises:
            LLMError: If generation fails
            ParsingError: If JSON parsing fails
        """
        content = await self.generate_completion(system, user, temperature, model)
        
        try:
            return safe_json_parse(content)
        except ValueError as e:
            logger.error(
                "Failed to parse LLM JSON response",
                context={"content_preview": content[:200]},
                exc_info=True
            )
            raise ParsingError(
                f"Failed to parse LLM JSON response: {str(e)}",
                details={"content_preview": content[:200]}
            ) from e
    
    def generate_html_sync(self, prompt: str) -> Tuple[str, Dict[str, Any]]:
        """
        Generate HTML content synchronously (for blog generation).
        
        Args:
            prompt: Full prompt for blog generation
            
        Returns:
            Tuple of (html_content, metadata)
            
        Raises:
            LLMError: If generation fails
        """
        try:
            logger.info("Generating HTML blog content")
            
            response = self.sync_client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert SEO content strategist and senior front-end writer. "
                            "When asked, you will output a single, fully-formed and valid HTML5 document only."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                # temperature=self.settings.LLM_TEMP_GENERATION,
            )
            
            html = response.choices[0].message.content or ""
            if not html:
                raise LLMError("LLM returned empty HTML content")
            
            meta = {
                "provider": self.provider,
                "model": response.model,
                "usage": response.usage.model_dump() if response.usage else None,
                "id": response.id,
            }
            
            logger.info(
                "HTML blog content generated successfully",
                context={"length": len(html), "model": response.model}
            )
            
            return html, meta
            
        except Exception as e:
            logger.error(
                "Failed to generate HTML content",
                context={"model": self.model, "error": str(e)},
                exc_info=True
            )
            raise LLMError(
                f"Failed to generate HTML content: {str(e)}",
                details={"model": self.model, "provider": self.provider}
            ) from e
