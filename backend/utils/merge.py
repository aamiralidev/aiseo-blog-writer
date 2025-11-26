"""
Merge utilities for combining user preferences with inferred settings.
"""
from typing import Optional
from models.domain import GenerationSettings, BrandVoice


def merge_generation_settings(
    override: Optional[GenerationSettings] = None,
    base: Optional[GenerationSettings] = None
) -> GenerationSettings:
    """
    Merge generation settings with user override taking precedence.
    
    Args:
        override: User-provided GenerationSettings (can be partial or None)
        base: Base/inferred GenerationSettings to use as fallback
        
    Returns:
        Merged GenerationSettings where user values override base values
    """
    # If no override provided, return base or default
    if override is None:
        return base or GenerationSettings()
    
    # If no base provided, return override
    if base is None:
        return override
    
    # Merge: use override value if provided, otherwise use base
    return GenerationSettings(
        tone=override.tone if override.tone is not None else base.tone,
        voice=override.voice if override.voice is not None else base.voice,
        style=override.style if override.style is not None else base.style,
        readability=override.readability if override.readability is not None else base.readability,
        intent=override.intent if override.intent is not None else base.intent,
        length_words=override.length_words if override.length_words is not None else base.length_words
    )


def merge_brand_voice(
    override: Optional[BrandVoice] = None,
    base: Optional[BrandVoice] = None
) -> BrandVoice:
    """
    Merge brand voice with user override taking precedence.
    
    Args:
        override: User-provided BrandVoice (can be partial or None)
        base: Base/inferred BrandVoice to use as fallback
        
    Returns:
        Merged BrandVoice where user values override base values
    """
    # If no override provided, return base or default
    if override is None:
        return base or BrandVoice()
    
    # If no base provided, return override
    if base is None:
        return override
    
    # Merge: use override value if provided (and non-empty), otherwise use base
    persona = override.persona if override.persona else base.persona
    audience = override.audience if override.audience else base.audience
    
    # Handle optional fields
    voice_guidelines = override.voice_guidelines if override.voice_guidelines else base.voice_guidelines
    
    # Handle list fields - prefer override if non-empty
    preferred_phrases = override.preferred_phrases if override.preferred_phrases else base.preferred_phrases
    banned_phrases = override.banned_phrases if override.banned_phrases else base.banned_phrases
    
    return BrandVoice(
        persona=persona,
        audience=audience,
        voice_guidelines=voice_guidelines,
        preferred_phrases=preferred_phrases,
        banned_phrases=banned_phrases
    )
