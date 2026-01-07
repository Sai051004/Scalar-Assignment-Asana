"""
Name generation utilities using Faker and realistic patterns.
"""
from faker import Faker
import random

fake = Faker()
Faker.seed(42)  # For reproducibility


def generate_user_name() -> str:
    """
    Generate realistic user name.
    
    Methodology:
    - Uses Faker which is based on census data
    - Reflects realistic demographic distributions
    """
    return fake.name()


def generate_email(name: str, domain: str) -> str:
    """
    Generate email from name and domain.
    
    Methodology:
    - Common patterns: first.last, firstlast, f.last, etc.
    """
    name_parts = name.lower().split()
    if len(name_parts) >= 2:
        first = name_parts[0]
        last = name_parts[-1]
        
        patterns = [
            f"{first}.{last}",
            f"{first}{last}",
            f"{first[0]}.{last}",
            f"{first}{last[0]}",
            f"{first}_{last}"
        ]
        local_part = random.choice(patterns)
    else:
        local_part = name.lower().replace(' ', '.')
    
    # Add numbers for uniqueness if needed (handled by caller)
    return f"{local_part}@{domain}"


def generate_team_name() -> str:
    """
    Generate realistic team name.
    
    Methodology:
    - Common patterns: [Function] Team, [Product] Team, [Area] Engineering
    """
    patterns = [
        f"{fake.word().title()} Team",
        f"{fake.word().title()} Engineering",
        f"{fake.word().title()} Product",
        f"{fake.company_suffix()} {fake.word().title()}",
        f"{fake.word().title()} & {fake.word().title()}"
    ]
    return random.choice(patterns)


def generate_company_name() -> str:
    """
    Generate realistic company name.
    
    Note: In production, this would use scraped data from YC, Crunchbase, etc.
    For now, we use Faker which generates realistic company names.
    """
    return fake.company()

