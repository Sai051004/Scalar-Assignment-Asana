"""
Generator for Organizations/Workspaces.
"""
import uuid
import logging
from datetime import datetime

from src.models.database import Database
from src.scrapers.company_names import get_company_names
from src.config import ORGANIZATION_NAME, ORGANIZATION_DOMAIN

logger = logging.getLogger(__name__)


def generate_organizations(db: Database, count: int = 1) -> list:
    """
    Generate organizations/workspaces.
    
    Methodology:
    - Organization names: Scraped from YC directory, Crunchbase (simulated with Faker)
    - Domain: Derived from organization name
    - IDs: UUIDv4 to simulate Asana's GID format
    - Timestamps: Current time for created_at/updated_at
    """
    logger.info(f"Generating {count} organization(s)...")
    
    org_names = get_company_names(count)
    organizations = []
    
    for i, name in enumerate(org_names):
        # Use configured name for first org, generated for others
        if i == 0:
            org_name = ORGANIZATION_NAME
            domain = ORGANIZATION_DOMAIN
        else:
            org_name = name
            domain = name.lower().replace(' ', '').replace(',', '') + '.com'
        
        org_id = str(uuid.uuid4())
        now = datetime.now()
        
        org = {
            'organization_id': org_id,
            'name': org_name,
            'domain': domain,
            'created_at': now,
            'updated_at': now
        }
        
        organizations.append(org)
        
        # Insert into database
        db.execute(
            """INSERT INTO organizations (organization_id, name, domain, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?)""",
            (org['organization_id'], org['name'], org['domain'], 
             org['created_at'], org['updated_at'])
        )
    
    logger.info(f"Generated {len(organizations)} organization(s)")
    return organizations

