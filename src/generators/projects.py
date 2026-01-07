"""
Generator for Projects and Sections.
"""
import uuid
import logging
import random
from typing import List, Dict

from src.models.database import Database
from src.scrapers.project_templates import get_project_names
from src.utils.dates import get_date_range, generate_created_at, generate_updated_at
from src.config import PROJECTS_PER_TEAM, PROJECT_TYPES, PROJECT_TYPE_DISTRIBUTION

logger = logging.getLogger(__name__)

# Standard sections for projects
STANDARD_SECTIONS = ['To Do', 'In Progress', 'In Review', 'Done']
CUSTOM_SECTIONS = {
    'product_development': ['Backlog', 'Sprint Planning', 'In Development', 'Testing', 'Deployed'],
    'marketing': ['Planning', 'Content Creation', 'Review', 'Published', 'Analyzing'],
    'operations': ['Planning', 'In Progress', 'Blocked', 'Completed', 'Archived']
}


def generate_projects(db: Database, teams: List[dict], users: List[dict]) -> List[dict]:
    """
    Generate projects and sections for teams.
    
    Methodology:
    - Project names: Derived from public Asana templates, GitHub project boards, ProductHunt
    - Project types: Distributed 50% product_development, 30% marketing, 20% operations
    - Projects per team: 3-8 projects (realistic range)
    - Sections: Standard sections plus type-specific sections
    """
    logger.info("Generating projects and sections...")
    
    projects = []
    start_date, end_date = get_date_range()
    
    # Get team memberships for assignment
    team_memberships = {}
    for team in teams:
        members = db.execute(
            "SELECT user_id FROM team_memberships WHERE team_id = ?",
            (team['team_id'],)
        ).fetchall()
        team_memberships[team['team_id']] = [m['user_id'] for m in members]
    
    for team in teams:
        # Number of projects per team
        num_projects = random.randint(PROJECTS_PER_TEAM[0], PROJECTS_PER_TEAM[1])
        
        # Assign project types based on distribution
        project_types = random.choices(
            PROJECT_TYPES,
            weights=[PROJECT_TYPE_DISTRIBUTION[t] for t in PROJECT_TYPES],
            k=num_projects
        )
        
        for project_type in project_types:
            project_id = str(uuid.uuid4())
            project_names = get_project_names(project_type, 1)
            project_name = project_names[0]
            
            created_at = generate_created_at(start_date, end_date)
            updated_at = generate_updated_at(created_at, None)
            
            # Project status: mostly active, some archived
            status = random.choices(['active', 'archived', 'completed'], weights=[0.85, 0.10, 0.05], k=1)[0]
            
            project = {
                'project_id': project_id,
                'team_id': team['team_id'],
                'name': project_name,
                'description': f"{project_type.replace('_', ' ').title()} project: {project_name}",
                'project_type': project_type,
                'status': status,
                'created_at': created_at,
                'updated_at': updated_at
            }
            
            projects.append(project)
            
            # Insert project
            db.execute(
                """INSERT INTO projects (project_id, team_id, name, description, project_type, status, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (project['project_id'], project['team_id'], project['name'], project['description'],
                 project['project_type'], project['status'], project['created_at'], project['updated_at'])
            )
            
            # Generate sections for project
            sections = generate_sections(db, project_id, project_type, created_at)
            project['sections'] = sections
    
    logger.info(f"Generated {len(projects)} projects")
    return projects


def generate_sections(db: Database, project_id: str, project_type: str, created_at) -> List[dict]:
    """
    Generate sections for a project.
    
    Methodology:
    - Standard sections: To Do, In Progress, In Review, Done
    - Type-specific sections: Based on project type (e.g., Sprint Planning for engineering)
    """
    sections = []
    
    # Get type-specific sections or use standard
    section_names = CUSTOM_SECTIONS.get(project_type, STANDARD_SECTIONS)
    
    for position, section_name in enumerate(section_names):
        section_id = str(uuid.uuid4())
        
        section = {
            'section_id': section_id,
            'project_id': project_id,
            'name': section_name,
            'position': position,
            'created_at': created_at
        }
        
        sections.append(section)
        
        # Insert section
        db.execute(
            """INSERT INTO sections (section_id, project_id, name, position, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (section['section_id'], section['project_id'], section['name'],
             section['position'], section['created_at'])
        )
    
    return sections

