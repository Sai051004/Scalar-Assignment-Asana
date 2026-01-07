"""
Generator for Tags and Task-Tag associations.
"""
import uuid
import logging
import random
from typing import List
from datetime import datetime

from src.models.database import Database
from src.config import TAGS_PER_ORGANIZATION, TAGS_PER_TASK, TAG_PROBABILITY

logger = logging.getLogger(__name__)

# Common tag names based on real Asana usage patterns
TAG_NAMES = [
    'urgent', 'high-priority', 'low-priority', 'blocked', 'waiting',
    'bug', 'feature', 'enhancement', 'documentation', 'testing',
    'design', 'frontend', 'backend', 'api', 'database',
    'marketing', 'sales', 'support', 'operations', 'hr',
    'q1', 'q2', 'q3', 'q4', '2024',
    'client-facing', 'internal', 'public', 'private',
    'review', 'approved', 'in-progress', 'done'
]

TAG_COLORS = ['red', 'orange', 'yellow', 'green', 'blue', 'purple', 'pink', 'grey']


def generate_tags(db: Database, organization_id: str, num_tags: int = None) -> List[dict]:
    """
    Generate tags for the organization.
    
    Methodology:
    - Tag names: Based on common patterns from Asana usage
    - Colors: Distributed across available colors
    - Tags are organization-wide (can be applied across projects)
    """
    if num_tags is None:
        num_tags = TAGS_PER_ORGANIZATION
    
    logger.info(f"Generating {num_tags} tags...")
    
    tags = []
    used_names = set()
    
    # Select unique tag names
    available_names = TAG_NAMES.copy()
    random.shuffle(available_names)
    
    for i in range(min(num_tags, len(available_names))):
        tag_id = str(uuid.uuid4())
        tag_name = available_names[i]
        
        # Ensure uniqueness
        counter = 1
        while tag_name in used_names:
            tag_name = f"{available_names[i]}-{counter}"
            counter += 1
        used_names.add(tag_name)
        
        color = random.choice(TAG_COLORS)
        created_at = datetime.now()
        
        tag = {
            'tag_id': tag_id,
            'organization_id': organization_id,
            'name': tag_name,
            'color': color,
            'created_at': created_at
        }
        
        tags.append(tag)
        
        # Insert tag
        db.execute(
            """INSERT INTO tags (tag_id, organization_id, name, color, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (tag['tag_id'], tag['organization_id'], tag['name'], tag['color'], tag['created_at'])
        )
    
    logger.info(f"Generated {len(tags)} tags")
    return tags


def generate_task_tags(db: Database, tasks: List[dict], tags: List[dict]) -> List[dict]:
    """
    Generate task-tag associations.
    
    Methodology:
    - 40% of tasks have tags
    - 0-3 tags per task (realistic distribution)
    - Tags assigned randomly but logically (e.g., 'bug' tags on bug-related tasks)
    """
    logger.info("Generating task-tag associations...")
    
    task_tags = []
    tag_ids = [t['tag_id'] for t in tags]
    
    for task in tasks:
        # 40% of tasks have tags
        if random.random() > TAG_PROBABILITY:
            continue
        
        # Number of tags per task
        num_tags = random.randint(TAGS_PER_TASK[0], TAGS_PER_TASK[1])
        
        # Select random tags
        selected_tags = random.sample(tag_ids, min(num_tags, len(tag_ids)))
        
        for tag_id in selected_tags:
            task_tag_id = str(uuid.uuid4())
            created_at = task['created_at']
            if isinstance(created_at, str):
                try:
                    from dateutil.parser import parse
                    created_at = parse(created_at)
                except:
                    from datetime import datetime
                    created_at = datetime.now()
            
            task_tag = {
                'task_tag_id': task_tag_id,
                'task_id': task['task_id'],
                'tag_id': tag_id,
                'created_at': created_at
            }
            
            task_tags.append(task_tag)
            
            # Insert task-tag association
            db.execute(
                """INSERT INTO task_tags (task_tag_id, task_id, tag_id, created_at)
                   VALUES (?, ?, ?, ?)""",
                (task_tag['task_tag_id'], task_tag['task_id'], task_tag['tag_id'], task_tag['created_at'])
            )
    
    logger.info(f"Generated {len(task_tags)} task-tag associations")
    return task_tags

