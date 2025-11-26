"""
SEO Scoring Service using Seokar.
Analyzes generated blog HTML and provides comprehensive SEO metrics.
"""
from typing import Dict, Any, Optional, List
from seokar import Seokar, SEOResultLevel

from core.logging import get_logger

logger = get_logger(__name__)


class SEOScoringService:
    """Service for analyzing SEO quality of generated blogs."""
    
    def __init__(self):
        """Initialize SEO scoring service."""
        pass
    
    def analyze_blog(
        self,
        html_content: str,
        url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze blog HTML for SEO quality.
        
        Args:
            html_content: The HTML content to analyze
            url: Optional URL for the blog (defaults to example.com)
            
        Returns:
            Dictionary containing SEO analysis results
        """
        try:
            # Use a default URL if none provided
            page_url = url or "https://example.com/blog"
            
            # Initialize analyzer
            analyzer = Seokar(html_content=html_content, url=page_url)
            
            # Perform analysis
            report = analyzer.analyze()
            
            # Extract and structure the key metrics
            result = self._structure_results(report)
            
            logger.info(
                "SEO analysis completed",
                context={
                    "score": result["overall_score"],
                    "critical_issues": result["critical_issues_count"],
                    "error_issues": result["error_issues_count"],
                    "warning_issues": result["warning_issues_count"]
                }
            )
            
            return result
            
        except Exception as e:
            logger.error(
                "Failed to analyze SEO",
                context={"error": str(e)},
                exc_info=True
            )
            # Return a default failed result
            return {
                "overall_score": 0,
                "critical_issues_count": 0,
                "error_issues_count": 0,
                "warning_issues_count": 0,
                "issues": [],
                "recommendations": [],
                "basic_seo": {},
                "content_quality": {},
                "error": str(e)
            }
    
    def _structure_results(self, report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Structure the Seokar report into a cleaner format.
        
        Args:
            report: Raw Seokar analysis report
            
        Returns:
            Structured SEO results
        """
        # Extract SEO health metrics
        
        # Extract basic SEO info
        basic_seo = report.get("basic_seo", {})
        
        # Extract content quality metrics
        content_quality = report.get("content_quality", {})
        
        # Extract headings info
        headings = report.get("headings", {})
        
        # Extract images info
        images = report.get("images", {})
        
        # Extract links info
        links = report.get("links", {})
        
        # Extract structured data
        structured_data = report.get("structured_data", {})
        
        seo_health = report.get("seo_health", {})
        # Filter and categorize issues
        issues = report.get("issues", [])
        critical_issues = []
        error_issues = []
        warning_issues = []
        
        for issue in issues:
            level_value = issue.get("level").value
            
            if level_value >= SEOResultLevel.CRITICAL.value:
                critical_issues.append(issue)
            elif level_value == SEOResultLevel.ERROR.value:
                error_issues.append(issue)
            elif level_value == SEOResultLevel.WARNING.value:
                warning_issues.append(issue)
        
        # Get top recommendations
        recommendations = report.get("recommendations", [])
        
        return {
            # Overall metrics
            "overall_score": seo_health.get("score", 0),
            "critical_issues_count": seo_health.get("critical_issues_count", 0),
            "error_issues_count": seo_health.get("error_issues_count", 0),
            "warning_issues_count": seo_health.get("warning_issues_count", 0),
            
            # Basic SEO
            "title": basic_seo.get("title"),
            "title_length": basic_seo.get("title_length"),
            "meta_description": basic_seo.get("meta_description"),
            "meta_description_length": basic_seo.get("meta_description_length"),
            "canonical_url": basic_seo.get("canonical_url"),
            "language": basic_seo.get("language"),
            "has_viewport": basic_seo.get("has_viewport", False),
            "has_favicon": basic_seo.get("has_favicon", False),
            
            # Content Quality
            "content_length": content_quality.get("content_length", 0),
            "word_count": content_quality.get("word_count", 0),
            "text_to_html_ratio": content_quality.get("text_to_html_ratio", 0),
            "readability_score": content_quality.get("readability_score"),
            
            # Headings
            "h1_count": headings.get("h1_count", 0),
            "h1_text": headings.get("h1_text", []),
            "total_headings": headings.get("total_headings", 0),
            "heading_hierarchy_valid": headings.get("hierarchy_valid", False),
            
            # Images
            "total_images": images.get("total_images", 0),
            "images_with_alt": images.get("images_with_alt", 0),
            "images_without_alt": images.get("images_without_alt", 0),
            
            # Links
            "total_links": links.get("total_links", 0),
            "internal_links": links.get("internal_links", 0),
            "external_links": links.get("external_links", 0),
            "nofollow_links": links.get("nofollow_links", 0),
            
            # Structured Data
            "has_structured_data": structured_data.get("has_structured_data", False),
            "schema_types": structured_data.get("schema_types", []),
            
            # Issues by severity
            "critical_issues": self._format_issues(critical_issues),
            "error_issues": self._format_issues(error_issues),
            "warning_issues": self._format_issues(warning_issues),
            
            # All issues (for detailed view)
            "all_issues": self._format_issues(issues),
            
            # Recommendations
            "recommendations": recommendations[:10] if recommendations else [],  # Top 10
        }
    
    def _format_issues(self, issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Format issues for cleaner storage and display.
        
        Args:
            issues: List of issue dictionaries
            
        Returns:
            Formatted issues list
        """
        formatted = []
        for issue in issues:
            level = issue.get("level")
            # Handle both enum objects and dict representations
            if hasattr(level, 'name'):
                level_name = level.name
            elif isinstance(level, dict):
                level_name = level.get("name", "UNKNOWN")
            else:
                level_name = "UNKNOWN"
            
            formatted.append({
                "type": issue.get("element_type"),
                "level": level_name,
                "message": issue.get("message"),
                "details": issue.get("details"),
                "recommendation": issue.get("recommendation")
            })
        return formatted
    
    def get_score_grade(self, score: int) -> str:
        """
        Convert numeric score to letter grade.
        
        Args:
            score: SEO score (0-100)
            
        Returns:
            Letter grade (A+, A, B+, etc.)
        """
        if score >= 95:
            return "A+"
        elif score >= 90:
            return "A"
        elif score >= 85:
            return "A-"
        elif score >= 80:
            return "B+"
        elif score >= 75:
            return "B"
        elif score >= 70:
            return "B-"
        elif score >= 65:
            return "C+"
        elif score >= 60:
            return "C"
        elif score >= 55:
            return "C-"
        elif score >= 50:
            return "D"
        else:
            return "F"
