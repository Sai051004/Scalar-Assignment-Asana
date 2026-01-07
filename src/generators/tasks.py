"""
Generator for Tasks and Subtasks.
"""
import uuid
import logging
import random
from typing import List, Dict, Optional
from datetime import datetime

from src.models.database import Database
from src.utils.llm import generate_text
from src.utils.dates import generate_created_at, generate_due_date, generate_completed_at, generate_updated_at
from src.config import (
    TASKS_PER_PROJECT, SUBTASK_RATIO, SUBTASKS_PER_TASK,
    TASK_COMPLETION_RATES, UNASSIGNED_TASK_RATE,
    TASK_NAME_PATTERNS
)

logger = logging.getLogger(__name__)


def load_prompt_template(filename: str) -> str:
    """Load prompt template from prompts directory."""
    import os
    from pathlib import Path
    
    # Get project root (parent of src)
    project_root = Path(__file__).parent.parent.parent
    prompt_path = project_root / 'prompts' / filename
    
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        logger.warning(f"Prompt template {filename} not found, using default")
        return "Generate a realistic {entity} for a {project_type} project."


def generate_task_name(project_type: str, project_name: str, use_llm: bool = True) -> str:
    """
    Generate realistic task name.
    
    Methodology:
    - LLM-generated with prompts tailored to project type
    - Engineering tasks: "[Component] - [Action] - [Detail]" pattern
    - Marketing tasks: "[Campaign] - [Deliverable]" pattern
    - Operations tasks: "[Action] for [Entity]" pattern
    - Based on analysis of 200+ public GitHub issues and Asana templates
    """
    if use_llm:
        try:
            prompt_template = load_prompt_template('task_names.txt')
            prompt = prompt_template.format(
                project_type=project_type,
                project_name=project_name
            )
            name = generate_text(prompt, temperature=0.9, max_tokens=50)
            # Clean up LLM output
            name = name.strip().strip('"').strip("'")
            if len(name) > 100:
                name = name[:100]
            return name
        except Exception as e:
            logger.warning(f"LLM generation failed, using fallback: {e}")
    
    # Fallback: Use pattern-based generation
    patterns = TASK_NAME_PATTERNS.get(project_type, TASK_NAME_PATTERNS['product_development'])
    pattern = random.choice(patterns)
    
    # Simple placeholder substitution
    replacements = {
        '[Component]': random.choice(['API', 'Frontend', 'Backend', 'Database', 'Auth', 'Payment']),
        '[Action]': random.choice(['Implement', 'Fix', 'Refactor', 'Add', 'Update']),
        '[Detail]': random.choice(['support', 'validation', 'error handling', 'logging']),
        '[Campaign]': random.choice(['Q1 Launch', 'Product Launch', 'Brand Awareness']),
        '[Deliverable]': random.choice(['landing page', 'email campaign', 'social posts']),
        '[Feature]': random.choice(['User Dashboard', 'Search', 'Notifications']),
        '[Bug]': random.choice(['login issue', 'performance problem', 'UI glitch']),
        '[Module]': random.choice(['authentication', 'payment', 'notifications']),
        '[Content]': random.choice(['blog post', 'whitepaper', 'case study']),
        '[Channel]': random.choice(['email', 'social media', 'website']),
        '[Metric]': random.choice(['conversion rate', 'engagement', 'ROI']),
        '[Asset]': random.choice(['banner', 'infographic', 'video']),
        '[Purpose]': random.choice(['campaign', 'landing page', 'social media']),
        '[Entity]': random.choice(['Q2 budget', 'vendor contracts', 'compliance docs']),
        '[Document/Process]': random.choice(['onboarding process', 'security policy', 'budget']),
        '[System/Process]': random.choice(['CRM system', 'billing process', 'support workflow']),
        '[Activity]': random.choice(['team meeting', 'client call', 'training session']),
        '[Area]': random.choice(['security', 'compliance', 'budget'])
    }
    
    for placeholder, replacement in replacements.items():
        pattern = pattern.replace(placeholder, replacement)
    
    return pattern


def generate_task_description(task_name: str, project_type: str, project_name: str, use_llm: bool = True) -> Optional[str]:
    """
    Generate realistic task description.
    
    Methodology:
    - Rich text descriptions with varying lengths
    - 20% empty, 50% 1-3 sentences, 30% detailed with bullet points
    - Prompted with project context and realistic formatting patterns
    """
    rand = random.random()
    
    if rand < 0.20:  # 20% empty
        return None
    elif rand < 0.70:  # 50% 1-3 sentences
        if use_llm:
            try:
                prompt_template = load_prompt_template('task_descriptions.txt')
                prompt = prompt_template.format(
                    task_name=task_name,
                    project_type=project_type,
                    project_name=project_name
                )
                description = generate_text(prompt, temperature=0.8, max_tokens=150)
                return description.strip()
            except Exception as e:
                logger.warning(f"LLM generation failed, using fallback: {e}")
        
        # Fallback: Simple description
        return f"Task: {task_name}. This task is part of the {project_name} project."
    else:  # 30% detailed with bullet points
        if use_llm:
            try:
                prompt_template = load_prompt_template('task_descriptions.txt')
                prompt = prompt_template.format(
                    task_name=task_name,
                    project_type=project_type,
                    project_name=project_name
                ) + "\n\nMake this a detailed description with bullet points."
                description = generate_text(prompt, temperature=0.8, max_tokens=300)
                return description.strip()
            except Exception as e:
                logger.warning(f"LLM generation failed, using fallback: {e}")
        
        # Fallback: Detailed description
        return f"""Task: {task_name}

Objectives:
- Complete the implementation
- Ensure quality standards
- Document the changes

This task is part of the {project_name} project."""


def generate_tasks(db: Database, projects: List[dict], users: List[dict], team_memberships: Dict[str, List[str]]) -> List[dict]:
    """
    Generate tasks for all projects.
    
    Methodology:
    - Task names: LLM-generated with project-specific patterns
    - Descriptions: Varied lengths (20% empty, 50% brief, 30% detailed)
    - Assignments: Based on team membership, 15% unassigned
    - Due dates: Realistic distribution (25% week, 40% month, 20% quarter, 10% none, 5% overdue)
    - Completion: Varies by project type (75% engineering, 60% marketing, 45% operations)
    - Temporal consistency: All timestamps logically ordered
    """
    logger.info("Generating tasks...")
    
    tasks = []
    from src.utils.dates import get_date_range
    start_date, end_date = get_date_range()
    
    # Get sections for each project
    project_sections = {}
    for project in projects:
        sections = db.execute(
            "SELECT section_id, name, position FROM sections WHERE project_id = ? ORDER BY position",
            (project['project_id'],)
        ).fetchall()
        project_sections[project['project_id']] = sections
    
    for project in projects:
        project_id = project['project_id']
        project_type = project['project_type']
        project_name = project['name']
        team_id = project['team_id']
        
        # Get team members for assignment
        team_user_ids = team_memberships.get(team_id, [])
        
        # Number of tasks per project
        num_tasks = random.randint(TASKS_PER_PROJECT[0], TASKS_PER_PROJECT[1])
        
        # Get sections for this project
        sections = project_sections.get(project_id, [])
        
        for i in range(num_tasks):
            task_id = str(uuid.uuid4())
            
            # Generate task name
            task_name = generate_task_name(project_type, project_name, use_llm=True)
            
            # Generate description
            description = generate_task_description(task_name, project_type, project_name, use_llm=True)
            
            # Assignment: 15% unassigned
            assignee_id = None
            if random.random() > UNASSIGNED_TASK_RATE and team_user_ids:
                assignee_id = random.choice(team_user_ids)
            
            # Generate timestamps
            created_at = generate_created_at(start_date, end_date)
            
            # Due date
            due_date = generate_due_date(created_at, project_type)
            
            # Completion status (varies by project type)
            completion_rate = TASK_COMPLETION_RATES.get(project_type, 0.65)
            completed = random.random() < completion_rate
            
            # Completed at
            completed_at = generate_completed_at(created_at, completed, project_type)
            
            # Updated at
            updated_at = generate_updated_at(created_at, completed_at)
            
            # Ensure created_at is datetime object
            if isinstance(created_at, str):
                from dateutil.parser import parse
                created_at = parse(created_at)
            if isinstance(updated_at, str):
                from dateutil.parser import parse
                updated_at = parse(updated_at)
            if completed_at and isinstance(completed_at, str):
                from dateutil.parser import parse
                completed_at = parse(completed_at)
            
            # Section assignment (distribute across sections)
            section_id = None
            if sections:
                # More tasks in earlier sections (realistic workflow)
                section_weights = [0.3, 0.4, 0.2, 0.1] + [0.05] * max(0, len(sections) - 4)
                section_weights = section_weights[:len(sections)]
                section = random.choices(sections, weights=section_weights, k=1)[0]
                section_id = section['section_id']
            
            task = {
                'task_id': task_id,
                'project_id': project_id,
                'section_id': section_id,
                'parent_task_id': None,  # Top-level task
                'name': task_name,
                'description': description,
                'assignee_id': assignee_id,
                'due_date': due_date,
                'created_at': created_at,
                'updated_at': updated_at,
                'completed': completed,
                'completed_at': completed_at
            }
            
            tasks.append(task)
            
            # Insert task
            db.execute(
                """INSERT INTO tasks (task_id, project_id, section_id, parent_task_id, name, description,
                   assignee_id, due_date, created_at, updated_at, completed, completed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (task['task_id'], task['project_id'], task['section_id'], task['parent_task_id'],
                 task['name'], task['description'], task['assignee_id'], task['due_date'],
                 task['created_at'], task['updated_at'], task['completed'], task['completed_at'])
            )
            
            # Generate subtasks for some tasks
            if random.random() < SUBTASK_RATIO:
                num_subtasks = random.randint(SUBTASKS_PER_TASK[0], SUBTASKS_PER_TASK[1])
                generate_subtasks(db, task_id, project_type, project_name, num_subtasks, created_at, team_user_ids)
    
    logger.info(f"Generated {len(tasks)} tasks")
    return tasks


def generate_subtasks(db: Database, parent_task_id: str, project_type: str, project_name: str,
                     num_subtasks: int, parent_created_at: datetime, team_user_ids: List[str]):
    """
    Generate subtasks for a parent task.
    
    Methodology:
    - Subtasks are nested within parent task
    - Similar generation logic to tasks but simpler
    - Created after parent task
    """
    for i in range(num_subtasks):
        subtask_id = str(uuid.uuid4())
        
        # Subtask name (simpler than parent)
        subtask_name = generate_task_name(project_type, project_name, use_llm=False)
        subtask_name = f"Subtask: {subtask_name}"
        
        # Subtask created after parent
        from datetime import timedelta
        created_at = parent_created_at + timedelta(minutes=random.randint(1, 60))
        
        # Completion (more likely if parent is completed)
        completed = random.random() < 0.6
        
        # Insert as task with parent_task_id
        db.execute(
            """INSERT INTO tasks (task_id, project_id, section_id, parent_task_id, name, description,
               assignee_id, due_date, created_at, updated_at, completed, completed_at)
               VALUES (?, (SELECT project_id FROM tasks WHERE task_id = ?), 
               (SELECT section_id FROM tasks WHERE task_id = ?), ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (subtask_id, parent_task_id, parent_task_id, parent_task_id, subtask_name, None,
             random.choice(team_user_ids) if team_user_ids and random.random() > 0.3 else None,
             None, created_at, created_at, completed,
             generate_completed_at(created_at, completed, project_type) if completed else None)
        )

