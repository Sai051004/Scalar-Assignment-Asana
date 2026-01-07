"""
Scraper for company names from real-world sources.
In production, this would scrape from Y Combinator directory, Crunchbase, etc.
For now, we use Faker to generate realistic company names.
"""
import logging
from faker import Faker

logger = logging.getLogger(__name__)
fake = Faker()


def get_company_names(count: int = 1) -> list:
    """
    Get company names from real-world sources.
    
    Methodology:
    - In production: Scrape from YC directory, Crunchbase, etc.
    - For now: Use Faker which generates realistic company names
    - Could be extended to use APIs or web scraping
    
    Returns:
        List of company names
    """
    names = []
    for _ in range(count):
        # Faker generates realistic company names
        # In production, this would fetch from:
        # - Y Combinator company directory
        # - Crunchbase API
        # - Similar startup databases
        name = fake.company()
        names.append(name)
    
    logger.info(f"Generated {len(names)} company names")
    return names

