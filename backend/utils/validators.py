"""
Validation utilities for SEO Writer API.
"""
from typing import Any, Dict, List, Optional
import json


def safe_json_parse(content: str) -> Dict[str, Any]:
    """
    Safely parse JSON content with fallback extraction.
    
    Args:
        content: String that may contain JSON
        
    Returns:
        Parsed dictionary
        
    Raises:
        ValueError: If JSON cannot be parsed
    """
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # Try to extract JSON from markdown code blocks or text
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(content[start:end + 1])
            except json.JSONDecodeError:
                pass
        raise ValueError(f"Could not parse JSON from content: {content[:100]}...")


def validate_links(links: List[Dict[str, str]], max_count: int = 10) -> List[Dict[str, str]]:
    """
    Validate and sanitize link list.
    
    Args:
        links: List of link dictionaries with 'title' and 'url'
        max_count: Maximum number of links allowed
        
    Returns:
        Validated and trimmed list of links
    """
    validated = []
    for link in links[:max_count]:
        if isinstance(link, dict) and "title" in link and "url" in link:
            title = str(link["title"]).strip()
            url = str(link["url"]).strip()
            if title and url:
                validated.append({"title": title, "url": url})
    return validated


def sanitize_list(items: Optional[List[str]], max_count: Optional[int] = None) -> List[str]:
    """
    Sanitize a list of strings.
    
    Args:
        items: List of strings to sanitize
        max_count: Maximum number of items to keep
        
    Returns:
        Sanitized list with duplicates removed
    """
    if not items:
        return []
    
    # Remove empty strings and strip whitespace
    cleaned = [str(item).strip() for item in items if item and str(item).strip()]
    
    # Remove duplicates while preserving order
    seen = set()
    unique = []
    for item in cleaned:
        item_lower = item.lower()
        if item_lower not in seen:
            seen.add(item_lower)
            unique.append(item)
    
    # Trim to max count if specified
    if max_count is not None:
        unique = unique[:max_count]
    
    return unique


def classify_query(text: str, max_words: int = 3) -> str:
    """
    Classify query as 'keyword' or 'topic' based on word count.
    
    Args:
        text: Query text to classify
        max_words: Maximum words for keyword classification
        
    Returns:
        'keyword' if <= max_words, 'topic' otherwise
    """
    if not text:
        return "keyword"
    word_count = len(text.strip().split())
    return "keyword" if word_count <= max_words else "topic"
