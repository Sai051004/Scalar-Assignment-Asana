"""
Main entry point for Asana seed data generator.
Orchestrates the generation of all entities in the correct order.
"""
import logging
import sys
import os
from pathlib import Path

# Setup logging
import colorlog

handler = colorlog.StreamHandler()
handler.setFormatter(colorlog.ColoredFormatter(
    '%(log_color)s%(levelname)s:%(name)s:%(message)s'
))

logger = logging.getLogger()
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.database import Database
from src.config import (
    DATABASE_PATH, SCHEMA_PATH, ORGANIZATION_SIZE,
    LOG_FILE, LOG_LEVEL
)
from src.generators.organizations import generate_organizations
from src.generators.users import generate_users
from src.generators.teams import generate_teams
from src.generators.projects import generate_projects
from src.generators.tasks import generate_tasks
from src.generators.comments import generate_comments
from src.generators.tags import generate_tags, generate_task_tags
from src.generators.custom_fields import generate_custom_fields
from src.generators.attachments import generate_attachments


def setup_logging():
    """Setup file logging."""
    os.makedirs('logs', exist_ok=True)
    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    logger.addHandler(file_handler)
    logger.setLevel(getattr(logging, LOG_LEVEL))


def get_team_memberships(db: Database) -> dict:
    """Get team memberships mapping."""
    memberships = {}
    rows = db.execute(
        "SELECT team_id, user_id FROM team_memberships"
    ).fetchall()
    
    for row in rows:
        team_id = row['team_id']
        if team_id not in memberships:
            memberships[team_id] = []
        memberships[team_id].append(row['user_id'])
    
    return memberships


def main():
    """Main orchestration function."""
    logger.info("=" * 60)
    logger.info("Asana Seed Data Generator")
    logger.info("=" * 60)
    logger.info(f"Organization size: {ORGANIZATION_SIZE} employees")
    logger.info(f"Database path: {DATABASE_PATH}")
    logger.info("")
    
    # Setup logging
    setup_logging()
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    
    # Remove existing database to ensure clean state
    if os.path.exists(DATABASE_PATH):
        logger.info(f"Removing existing database: {DATABASE_PATH}")
        os.remove(DATABASE_PATH)
    
    # Initialize database
    db = Database(DATABASE_PATH)
    try:
        db.connect()
        
        # Create schema
        logger.info("Creating database schema...")
        # Get absolute path to schema
        schema_abs_path = Path(__file__).parent.parent / SCHEMA_PATH
        db.execute_script(str(schema_abs_path))
        logger.info("Schema created successfully")
        logger.info("")
        
        # Generate data in order (respecting dependencies)
        logger.info("Starting data generation...")
        logger.info("")
        
        # 1. Organizations
        logger.info("Step 1/8: Generating organizations...")
        organizations = generate_organizations(db, count=1)
        organization = organizations[0]
        logger.info("")
        
        # 2. Users
        logger.info("Step 2/8: Generating users...")
        users = generate_users(db, organization['organization_id'], ORGANIZATION_SIZE)
        logger.info("")
        
        # 3. Teams
        logger.info("Step 3/8: Generating teams...")
        teams = generate_teams(db, organization['organization_id'], users)
        logger.info("")
        
        # 4. Projects and Sections
        logger.info("Step 4/8: Generating projects and sections...")
        projects = generate_projects(db, teams, users)
        logger.info("")
        
        # 5. Tasks
        logger.info("Step 5/8: Generating tasks and subtasks...")
        team_memberships = get_team_memberships(db)
        tasks = generate_tasks(db, projects, users, team_memberships)
        logger.info("")
        
        # 6. Comments
        logger.info("Step 6/8: Generating comments...")
        comments = generate_comments(db, tasks, users)
        logger.info("")
        
        # 7. Tags
        logger.info("Step 7/8: Generating tags...")
        tags = generate_tags(db, organization['organization_id'])
        task_tags = generate_task_tags(db, tasks, tags)
        logger.info("")
        
        # 8. Custom Fields
        logger.info("Step 8/9: Generating custom fields...")
        custom_fields, custom_field_values = generate_custom_fields(db, projects, users)
        logger.info("")
        
        # 9. Attachments
        logger.info("Step 9/9: Generating attachments...")
        attachments = generate_attachments(db, tasks)
        logger.info("")
        
        # Print summary
        logger.info("=" * 60)
        logger.info("Generation Complete!")
        logger.info("=" * 60)
        logger.info(f"Organizations: {db.get_count('organizations')}")
        logger.info(f"Users: {db.get_count('users')}")
        logger.info(f"Teams: {db.get_count('teams')}")
        logger.info(f"Projects: {db.get_count('projects')}")
        logger.info(f"Sections: {db.get_count('sections')}")
        logger.info(f"Tasks: {db.get_count('tasks')}")
        logger.info(f"Comments: {db.get_count('comments')}")
        logger.info(f"Tags: {db.get_count('tags')}")
        logger.info(f"Task-Tag associations: {db.get_count('task_tags')}")
        logger.info(f"Custom Fields: {db.get_count('custom_field_definitions')}")
        logger.info(f"Custom Field Values: {db.get_count('custom_field_values')}")
        logger.info(f"Attachments: {db.get_count('attachments')}")
        logger.info("")
        logger.info(f"Database saved to: {DATABASE_PATH}")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Error during generation: {e}", exc_info=True)
        raise
    finally:
        db.close()


if __name__ == '__main__':
    main()

