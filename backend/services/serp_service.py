"""
SERP Service for fetching search engine results.
Handles SerpAPI integration with error handling and pagination.
"""
from typing import Any, Dict, List
import httpx
from pydantic import ValidationError

from core.config import Settings
from core.exceptions import SerpAPIError
from core.logging import get_logger
from models.domain import SerpResult

logger = get_logger(__name__)


class SerpService:
    """Service for interacting with SerpAPI."""
    
    SERPAPI_ENDPOINT = "https://serpapi.com/search.json"
    
    def __init__(self, settings: Settings):
        """
        Initialize SERP service.
        
        Args:
            settings: Application settings
        """
        self.settings = settings
        self.api_key = settings.SERPAPI_KEY
    
    async def fetch_results(
        self,
        query: str,
        *,
        hl: str | None = None,
        gl: str | None = None,
        top: int | None = None,
        page_size: int | None = None,
        max_pages: int | None = None
    ) -> List[SerpResult]:
        """
        Fetch SERP results with pagination.
        
        Args:
            query: Search query
            hl: Language (defaults to settings)
            gl: Geo-location (defaults to settings)
            top: Number of results to fetch (defaults to settings)
            page_size: Results per page (defaults to settings)
            max_pages: Maximum pages to fetch (defaults to settings)
            
        Returns:
            List of SERP results
            
        Raises:
            SerpAPIError: If API request fails
        """
        hl = hl or self.settings.SERP_DEFAULT_HL
        gl = gl or self.settings.SERP_DEFAULT_GL
        top = top or self.settings.SERP_TOP_RESULTS
        page_size = page_size or self.settings.SERP_PAGE_SIZE
        max_pages = max_pages or self.settings.SERP_MAX_PAGES
        
        logger.info(
            "Fetching SERP results",
            context={"query": query, "hl": hl, "gl": gl, "top": top}
        )
        
        results: List[SerpResult] = []
        start = 0
        pages = 0
        
        try:
            while len(results) < top and pages < max_pages:
                data = await self._fetch_page(
                    query=query,
                    hl=hl,
                    gl=gl,
                    num=min(page_size, top - len(results)),
                    start=start
                )
                
                organic = data.get("organic_results", []) or []
                normalized = self._normalize_results(organic)
                
                if not normalized:
                    logger.warning(
                        "No more SERP results available",
                        context={"page": pages, "start": start}
                    )
                    break
                
                results.extend(normalized)
                start += len(organic) if organic else page_size
                pages += 1
            
            # Deduplicate by URL and trim to top
            results = self._deduplicate_results(results, top)
            
            logger.info(
                "SERP results fetched successfully",
                context={"count": len(results), "pages": pages}
            )
            
            return results
            
        except Exception as e:
            logger.error(
                "Failed to fetch SERP results",
                context={"query": query, "error": str(e)},
                exc_info=True
            )
            raise SerpAPIError(
                f"Failed to fetch SERP results: {str(e)}",
                details={"query": query}
            ) from e
    
    async def _fetch_page(
        self,
        query: str,
        hl: str,
        gl: str,
        num: int,
        start: int
    ) -> Dict[str, Any]:
        """
        Fetch a single page of SERP results.
        
        Args:
            query: Search query
            hl: Language
            gl: Geo-location
            num: Number of results per page
            start: Starting position
            
        Returns:
            Raw API response data
            
        Raises:
            SerpAPIError: If API request fails
        """
        params = {
            "engine": "google",
            "q": query,
            "num": num,
            "start": start,
            "hl": hl,
            "gl": gl,
            "api_key": self.api_key,
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.settings.API_TIMEOUT) as client:
                response = await client.get(self.SERPAPI_ENDPOINT, params=params)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(
                "SerpAPI HTTP error",
                context={"status_code": e.response.status_code, "start": start}
            )
            raise SerpAPIError(
                f"SerpAPI returned status {e.response.status_code}",
                details={"status_code": e.response.status_code, "start": start}
            ) from e
        except httpx.RequestError as e:
            logger.error(
                "SerpAPI request error",
                context={"error": str(e)}
            )
            raise SerpAPIError(
                f"SerpAPI request failed: {str(e)}",
                details={"error_type": type(e).__name__}
            ) from e
    
    def _normalize_results(self, items: List[Dict[str, Any]]) -> List[SerpResult]:
        """
        Normalize raw SERP items to SerpResult models.
        
        Args:
            items: Raw SERP items from API
            
        Returns:
            List of normalized SerpResult objects
        """
        normalized: List[SerpResult] = []
        
        for item in items or []:
            try:
                normalized.append(
                    SerpResult(
                        rank=item.get("position") or item.get("rank") or (len(normalized) + 1),
                        title=item.get("title", "Untitled"),
                        url=item.get("link") or item.get("url"),
                        snippet=item.get("snippet"),
                        displayed_link=item.get("displayed_link"),
                    )
                )
            except ValidationError as e:
                logger.warning(
                    "Failed to normalize SERP item",
                    context={"item": item, "error": str(e)}
                )
                continue
        
        return normalized
    
    def _deduplicate_results(
        self,
        results: List[SerpResult],
        max_count: int
    ) -> List[SerpResult]:
        """
        Deduplicate results by URL and trim to max count.
        
        Args:
            results: List of SERP results
            max_count: Maximum number of results to keep
            
        Returns:
            Deduplicated and trimmed list
        """
        seen = set()
        deduped: List[SerpResult] = []
        
        for result in results:
            url = str(result.url).strip().lower()
            if url and url not in seen:
                seen.add(url)
                deduped.append(result)
            if len(deduped) >= max_count:
                break
        
        # Re-rank after deduplication
        for i, result in enumerate(deduped, start=1):
            result.rank = i
        
        return deduped
