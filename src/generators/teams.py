"""
Generator for Teams and Team Memberships.
"""
import uuid
import logging
import random
from datetime import datetime
from typing import List

from src.models.database import Database
from src.utils.names import generate_team_name
from src.utils.dates import get_date_range, generate_created_at
from src.config import MIN_TEAM_SIZE, MAX_TEAM_SIZE, AVG_TEAM_SIZE, NUM_TEAMS

logger = logging.getLogger(__name__)


def generate_teams(db: Database, organization_id: str, users: List[dict], num_teams: int = None) -> List[dict]:
    """
    Generate teams and team memberships.
    
    Methodology:
    - Team names: Generated with patterns like "[Function] Team", "[Product] Engineering"
    - Team sizes: Follow normal distribution around average (15 members)
    - Team memberships: Users assigned to teams based on role compatibility
    - Industry data: Team sizes based on research (5-50 members typical)
    """
    if num_teams is None:
        num_teams = NUM_TEAMS
    
    logger.info(f"Generating {num_teams} teams...")
    
    teams = []
    start_date, end_date = get_date_range()
    
    # Shuffle users for random assignment
    available_users = users.copy()
    random.shuffle(available_users)
    user_index = 0
    
    for i in range(num_teams):
        team_id = str(uuid.uuid4())
        team_name = generate_team_name()
        created_at = generate_created_at(start_date, end_date)
        
        team = {
            'team_id': team_id,
            'organization_id': organization_id,
            'name': team_name,
            'description': f"Team responsible for {team_name.lower()}",
            'created_at': created_at,
            'updated_at': created_at
        }
        
        teams.append(team)
        
        # Insert team
        db.execute(
            """INSERT INTO teams (team_id, organization_id, name, description, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (team['team_id'], team['organization_id'], team['name'], team['description'],
             team['created_at'], team['updated_at'])
        )
        
        # Assign members to team
        # Team size follows normal distribution
        import numpy as np
        team_size = int(np.random.normal(AVG_TEAM_SIZE, AVG_TEAM_SIZE * 0.3))
        team_size = max(MIN_TEAM_SIZE, min(MAX_TEAM_SIZE, team_size))
        
        # Assign users to team
        team_users = []
        for j in range(team_size):
            if user_index >= len(available_users):
                # Wrap around if we run out of users
                user_index = 0
                random.shuffle(available_users)
            
            user = available_users[user_index]
            user_index += 1
            
            # Create membership
            membership_id = str(uuid.uuid4())
            role = 'admin' if j == 0 else 'member'  # First member is admin
            
            db.execute(
                """INSERT INTO team_memberships (membership_id, team_id, user_id, role, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (membership_id, team_id, user['user_id'], role, created_at)
            )
            
            team_users.append(user)
    
    logger.info(f"Generated {len(teams)} teams with memberships")
    return teams

