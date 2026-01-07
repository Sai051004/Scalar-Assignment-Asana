"""
Scraper for project templates and patterns.
In production, this would fetch from public Asana templates, GitHub project boards, etc.
"""
import logging
import random

logger = logging.getLogger(__name__)

# Project name templates based on common patterns
# In production, these would be scraped from:
# - Public Asana templates
# - GitHub project boards
# - ProductHunt launches
# - Industry-specific project databases

PROJECT_TEMPLATES = {
    'product_development': [
        'Q1 Product Roadmap',
        'Sprint Planning',
        'Feature: User Authentication',
        'Bug Triage',
        'API Refactoring',
        'Mobile App Redesign',
        'Performance Optimization',
        'Security Audit',
        'Database Migration',
        'CI/CD Pipeline',
        'Testing Infrastructure',
        'Documentation Update'
    ],
    'marketing': [
        'Q1 Marketing Campaign',
        'Product Launch: {product}',
        'Social Media Strategy',
        'Content Calendar',
        'SEO Optimization',
        'Email Marketing Campaign',
        'Webinar Series',
        'Brand Refresh',
        'Customer Acquisition',
        'Retention Campaign',
        'Analytics & Reporting',
        'Partnership Outreach'
    ],
    'operations': [
        'Quarterly Planning',
        'Budget Review',
        'Process Improvement',
        'Compliance Audit',
        'Team Onboarding',
        'Vendor Management',
        'Facilities Planning',
        'IT Infrastructure',
        'Security Compliance',
        'HR Initiatives',
        'Legal Review',
        'Risk Management'
    ]
}


def get_project_names(project_type: str, count: int = 1) -> list:
    """
    Get project names based on type.
    
    Methodology:
    - Uses templates derived from public sources
    - In production: Scrape from Asana templates, GitHub, ProductHunt
    - Variants generated with LLM or pattern substitution
    
    Args:
        project_type: Type of project ('product_development', 'marketing', 'operations')
        count: Number of project names to generate
        
    Returns:
        List of project names
    """
    templates = PROJECT_TEMPLATES.get(project_type, PROJECT_TEMPLATES['product_development'])
    
    names = []
    for _ in range(count):
        # Select template and optionally modify
        base_name = random.choice(templates)
        
        # Simple variations (in production, use LLM for more variety)
        variations = [
            base_name,
            f"{base_name} 2024",
            f"{base_name} - Phase 1",
            base_name.replace(':', ''),
        ]
        names.append(random.choice(variations))
    
    logger.info(f"Generated {len(names)} project names for type: {project_type}")
    return names

