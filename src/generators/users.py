"""
Generator for Users.
"""
import uuid
import logging
import random
from datetime import datetime
from typing import List

from src.models.database import Database
from src.utils.names import generate_user_name, generate_email
from src.config import ORGANIZATION_SIZE

logger = logging.getLogger(__name__)


def generate_users(db: Database, organization_id: str, count: int) -> List[dict]:
    """
    Generate users for the organization.
    
    Methodology:
    - User names: Generated from census data (via Faker) reflecting realistic demographic distributions
    - Emails: Derived from names with common patterns (first.last, firstlast, etc.)
    - Roles: Distributed across common enterprise roles
    - IDs: UUIDv4 to simulate Asana's GID format
    - Timestamps: Distributed over organization history
    """
    logger.info(f"Generating {count} users...")
    
    # Get existing emails from database to avoid duplicates
    existing_emails = set()
    try:
        cursor = db.conn.execute("SELECT email FROM users")
        for row in cursor.fetchall():
            existing_emails.add(row['email'])
    except Exception as e:
        logger.warning(f"Could not fetch existing emails: {e}")
    
    users = []
    email_set = existing_emails.copy()  # Track emails for uniqueness (include existing)
    roles = ['Engineer', 'Product Manager', 'Designer', 'Marketing Manager', 
             'Operations Manager', 'Sales', 'Support', 'Executive', 'Analyst', 'Manager']
    role_weights = [0.25, 0.10, 0.08, 0.12, 0.10, 0.10, 0.08, 0.02, 0.10, 0.05]
    
    # Generate users over time (more users added recently)
    from src.utils.dates import get_date_range, generate_created_at
    start_date, end_date = get_date_range()
    
    for i in range(count):
        name = generate_user_name()
        domain = organization_id.split('@')[0] if '@' in organization_id else 'company.com'
        
        # Generate unique email
        base_email = generate_email(name, domain)
        email = base_email
        counter = 1
        while email in email_set:
            email = f"{base_email.split('@')[0]}{counter}@{base_email.split('@')[1]}"
            counter += 1
        email_set.add(email)
        
        # Assign role based on distribution
        role = random.choices(roles, weights=role_weights, k=1)[0]
        
        user_id = str(uuid.uuid4())
        created_at = generate_created_at(start_date, end_date)
        
        user = {
            'user_id': user_id,
            'organization_id': organization_id,
            'email': email,
            'name': name,
            'role': role,
            'created_at': created_at,
            'updated_at': created_at
        }
        
        users.append(user)
        
        # Insert into database
        db.execute(
            """INSERT INTO users (user_id, organization_id, email, name, role, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user['user_id'], user['organization_id'], user['email'], user['name'],
             user['role'], user['created_at'], user['updated_at'])
        )
    
    logger.info(f"Generated {len(users)} users")
    return users

