"""
Prompt Builder for SEO blog generation.
Constructs comprehensive prompts from context and settings.
"""
from typing import Any, Dict, List, Optional

from models.domain import ContextBundle, GenerationSettings, BrandVoice, SEOConfig, SerpResult


def _get_attr(obj: Any, path: str, default=None):
    """Safely get nested attribute from object or dict."""
    if obj is None:
        return default
    
    current = obj
    for key in path.split('.'):
        if current is None:
            return default
        if isinstance(current, dict):
            current = current.get(key)
        else:
            current = getattr(current, key, None)
    
    return current if current is not None else default


def _format_list(label: str, items: List[str], bullet: str = "-") -> str:
    """Format a list with label."""
    if not items:
        return ""
    body = "\n".join([f"{bullet} {item}" for item in items])
    return f"{label}:\n{body}\n"


def _format_links(label: str, links: List[Dict[str, str]]) -> str:
    """Format links with label."""
    if not links:
        return ""
    lines = []
    for link in links[:10]:
        title = link.get("title", "").strip()
        url = link.get("url", "").strip()
        if title and url:
            lines.append(f"- {title} — {url}")
    if not lines:
        return ""
    return f"{label} (up to 10, use all that are relevant):\n" + "\n".join(lines) + "\n"


def build_seo_blog_prompt(
    context_bundle: ContextBundle,
    internal_links: List[Dict[str, str]],
    external_links: List[Dict[str, str]],
    generation_settings: GenerationSettings,
    brand_voice: BrandVoice,
    seo_config: SEOConfig,
) -> str:
    """
    Build comprehensive SEO blog generation prompt.
    
    Args:
        context_bundle: Context with SERP data and inferred settings
        internal_links: Internal links to include
        external_links: External links to include
        generation_settings: Merged generation settings
        brand_voice: Merged brand voice
        seo_config: SEO configuration
        
    Returns:
        Complete prompt string
    """
    lines: List[str] = []
    
    # System/role priming
    lines.append(
        "You are an expert SEO content strategist and senior front-end writer. "
        "Generate a complete, production-ready HTML5 blog article that is search-optimized and editorially strong."
    )
    
    # Output constraints
    lines.append(
        "\nHARD REQUIREMENTS (do not violate):\n"
        "- Output VALID HTML5 only (no surrounding markdown fences, no commentary).\n"
        "- Include exactly one <h1>. Use <h2> and <h3> as needed.\n"
        "- Include <title> (~50-60 chars) and <meta name=\"description\"> (~140-160 chars) suitable for indexing.\n"
        "- No images or <img> tags.\n"
        "- Mobile-first, responsive layout.\n"
        "- Use accessible semantics (landmarks like <header>, <main>, <section>, <aside>, <footer>, descriptive link text, ARIA only if necessary).\n"
        "- Do NOT hallucinate facts; rely on provided context and authoritative sources."
    )
    
    # Styling framework
    fw = seo_config.styling_framework
    if fw == "tailwindcss":
        lines.append("For styling, use Tailwind CSS utility classes only.")
    elif fw == "bootstrap5":
        lines.append("For styling, use Bootstrap 5 classes only (no jQuery).")
    
    if seo_config.include_faq:
        lines.append("Include FAQs as per standard in both body and script (ld+json)")
    
    # Brand voice & style
    brand_section: List[str] = []
    if brand_voice.persona:
        brand_section.append(f"- Persona: {brand_voice.persona}")
    if brand_voice.audience:
        brand_section.append(f"- Target audience: {brand_voice.audience}")
    if generation_settings.tone:
        brand_section.append(f"- Tone: {generation_settings.tone}")
    if generation_settings.voice:
        brand_section.append(f"- Narrative voice: {generation_settings.voice} (e.g., second person = 'you')")
    if generation_settings.style:
        brand_section.append(f"- Writing style: {generation_settings.style}")
    if generation_settings.readability:
        brand_section.append(f"- Readability level: {generation_settings.readability}")
    if generation_settings.intent:
        brand_section.append(f"- Primary intent: {generation_settings.intent}")
    if generation_settings.length_words:
        brand_section.append(f"- Target length: ~{int(generation_settings.length_words)} words (±15%)")
    if brand_voice.voice_guidelines:
        brand_section.append(f"- Voice guidelines: {brand_voice.voice_guidelines}")
    if brand_voice.preferred_phrases:
        brand_section.append(_format_list("- Preferred phrases", brand_voice.preferred_phrases).rstrip())
    if brand_voice.banned_phrases:
        brand_section.append(_format_list("- Avoid these phrases", brand_voice.banned_phrases).rstrip())
    
    if brand_section:
        lines.append("\nBRAND VOICE & STYLE:\n" + "\n".join(brand_section))
    
    # SEO directives
    seo_lines: List[str] = []
    if seo_config.primary_keyword:
        seo_lines.append(f"- Primary keyword: {seo_config.primary_keyword}")
    if seo_config.secondary_keywords:
        seo_lines.append(_format_list("- Secondary keywords", seo_config.secondary_keywords).rstrip())
    if context_bundle.coverage_keywords:
        seo_lines.append(_format_list("- Coverage keywords (broader topical terms)", context_bundle.coverage_keywords).rstrip())
    if context_bundle.coverage_topics:
        seo_lines.append(_format_list("- Coverage topics (ensure depth and breadth)", context_bundle.coverage_topics).rstrip())
    if seo_config.keyword_density is not None:
        seo_lines.append(f"- Target keyword density for primary keyword: {seo_config.keyword_density:.2f}% (avoid keyword stuffing; prioritize naturalness).")
    
    if seo_lines:
        lines.append("\nSEO DIRECTIVES:\n" + "\n".join(seo_lines))
    
    # Engagement techniques
    if context_bundle.inferred_engagement_techniques:
        lines.append("\nENGAGEMENT TECHNIQUES (use naturally where appropriate):\n" + _format_list("", context_bundle.inferred_engagement_techniques).strip())
    
    # SERP references
    if context_bundle.results:
        serp_block = []
        serp_block.append("Use the following SERP titles/snippets only as topical guidance. Do NOT copy; aim to cover gaps and provide superior clarity:")
        for r in context_bundle.results[:10]:
            row = f"- #{r.rank} | {r.title} — {r.url}"
            if r.snippet:
                row += f"\n  Snippet: {r.snippet}"
            serp_block.append(row)
        lines.append("\nTOPICAL LANDSCAPE (SERP context):\n" + "\n".join(serp_block))
    
    # Links policy
    link_lines: List[str] = []
    if internal_links:
        link_lines.append(_format_links("Internal links (provided)", internal_links).rstrip())
    if external_links:
        link_lines.append(_format_links("External links (provided)", external_links).rstrip())
    
    link_lines.append(
        "- You may include up to 5 internal and up to 5 external links in total.\n"
        "- If fewer than the maximum are provided, you may silently include additional links:\n"
        "  - Internal: you may invent sensible slugs/paths under our domain and titles that fit the article's IA; these will be created later.\n"
        "  - External: ONLY authoritative sources (industry reports, academic research, government/standards bodies, established publications). Prefer deep, citation-worthy pages over homepages.\n"
        "- Always use descriptive, non-spammy anchor text; avoid over-optimized exact matches.\n"
        "- Link only when contextually valuable. No broken links."
        "Don't include navigation or header links. When we say internal links, it means links to other internal blogs within the content naturally. If provided, good. Otherwise, suggest yourself with href starting from / and make sure its relavent to current blog and is used naturally in the content."
    )
    lines.append("\nLINKING POLICY:\n" + "\n".join(link_lines))
    
    # Structure
    structure_lines = [
        "- Begin with a compelling, promise-driven introduction that tees up the reader's problem and the payoff.",
        "- Use one <h1> for the overall topic; break sections with <section> and use <h2> and optional <h3> for scannability.",
        "- Include SEO-friendly callout sections as appropriate, implemented as <section> with a heading and content, e.g.:",
        "  - Tip, Note, Warning, Disclaimer, Key Takeaways, Quick Checklist, Pro/Con, Common Mistakes.",
        "- Include a concise conclusion with next steps or a CTA aligned to the brand intent.",
    ]
    if seo_config.include_faq:
        structure_lines.append(
            "- Add an <h2> FAQs with multiple <h3> question/answer pairs in the body, and include FAQPage JSON-LD in the head."
        )
    structure_lines.extend([
        "- Use schema.org Article metadata (author can be 'Editorial Team' if not provided; use publish date = today if needed).",
        "- Do not include images, galleries, or video embeds.",
    ])
    lines.append("\nSTRUCTURE & SEMANTICS:\n" + "\n".join(structure_lines))
    
    # On-page optimization
    onpage_lines = [
        "- Place the primary keyword (if provided) early in the <title>, in <meta description>, and within the first 100 words where natural.",
        "- Use secondary keywords and coverage terms naturally in headings and body to improve topical completeness.",
        "- Keep paragraphs short, use lists and tables where helpful.",
        "- Avoid fluff, filler, and clichés; prefer concrete guidance and examples.",
        "- Ensure internal link targets make sense in context; avoid orphan paragraphs with dangling links.",
        "- Validate that there is exactly one <h1>.",
    ]
    lines.append("\nON-PAGE MICRO-OPTIMIZATIONS:\n" + "\n".join(onpage_lines))
    
    # Blog title
    if context_bundle.blog_title:
        lines.append(f"\nWORKING BLOG TITLE (may refine):\n- {context_bundle.blog_title}")
    
    # Final rules
    final_rules = [
        "DELIVERABLE: Return a single, fully-formed HTML document (<!doctype html> ... </html>) ready for production.",
        "Do not include any explanations, comments for reviewers, or markdown, only the HTML.",
        "If you add proposed links beyond those provided, just include them naturally; do not label them as proposed.",
        "Ensure all external links are reputable and relevant to claims they support.",
        "Don't add any thing like 'Published by Editorial Team', publication date, or copyright information. It's already added for all blogs by our CMS.",
        "If FAQs are enabled, ensure body FAQs and FAQPage JSON-LD questions/answers align exactly.",
    ]
    lines.append("\nFINAL RULES:\n" + "\n".join(final_rules))
    
    # Quality guardrails
    guardrails = [
        "- If a claim is likely to be contested, attribute it briefly with a link to an authoritative source.",
        "- Avoid keyword stuffing; prioritize clarity and usefulness.",
        "- Do not fabricate statistics or research; omit uncertain specifics rather than invent them.",
    ]
    lines.append("\nQUALITY GUARDRAILS:\n" + "\n".join(guardrails))
    
    return "\n".join([s for s in lines if s and s.strip()])
