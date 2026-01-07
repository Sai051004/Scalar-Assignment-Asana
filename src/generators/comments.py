"""
Generator for Comments/Stories.
"""
import uuid
import logging
import random
from typing import List
from datetime import datetime, timedelta

from src.models.database import Database
from src.utils.llm import generate_text
from src.config import COMMENTS_PER_TASK, COMMENT_PROBABILITY

logger = logging.getLogger(__name__)

COMMENT_TEMPLATES = [
    "Working on this now.",
    "This is blocked by {dependency}.",
    "Completed! Ready for review.",
    "Need more information about {detail}.",
    "Moving this to {section}.",
    "Assigned to @{user}.",
    "Due date updated to {date}.",
    "Added {attachment}.",
    "This looks good to me.",
    "Can we discuss this in the next meeting?",
    "Following up on this task.",
    "Status update: {status}."
]


def generate_comment_text(task_name: str, use_llm: bool = False) -> str:
    """
    Generate realistic comment text.
    
    Methodology:
    - Mix of LLM-generated and template-based comments
    - Realistic activity patterns (updates, questions, status changes)
    - Based on patterns from Asana community templates
    """
    if use_llm and random.random() < 0.3:  # 30% LLM-generated
        try:
            prompt = f"Generate a realistic comment/update for a task named '{task_name}' in a project management system. Keep it brief (1-2 sentences)."
            comment = generate_text(prompt, temperature=0.9, max_tokens=50)
            return comment.strip()
        except Exception as e:
            logger.warning(f"LLM generation failed, using template: {e}")
    
    # Use template-based generation
    template = random.choice(COMMENT_TEMPLATES)
    
    # Simple placeholder substitution
    replacements = {
        '{dependency}': random.choice(['task #123', 'API access', 'design approval']),
        '{detail}': random.choice(['requirements', 'timeline', 'scope']),
        '{section}': random.choice(['In Progress', 'In Review', 'Done']),
        '{user}': random.choice(['john', 'sarah', 'mike']),
        '{date}': 'next week',
        '{attachment}': random.choice(['design file', 'document', 'spreadsheet']),
        '{status}': random.choice(['in progress', 'blocked', 'almost done'])
    }
    
    for placeholder, replacement in replacements.items():
        template = template.replace(placeholder, replacement)
    
    return template


def generate_comments(db: Database, tasks: List[dict], users: List[dict]) -> List[dict]:
    """
    Generate comments for tasks.
    
    Methodology:
    - 60% of tasks have at least one comment
    - 0-8 comments per task (realistic distribution)
    - Comments created after task creation
    - Assigned to task assignee or team members
    """
    logger.info("Generating comments...")
    
    comments = []
    user_ids = [u['user_id'] for u in users]
    
    # Get task assignees for comment assignment
    task_assignees = {}
    for task in tasks:
        assignee = task.get('assignee_id')
        if assignee:
            task_assignees[task['task_id']] = assignee
    
    for task in tasks:
        # 60% of tasks have comments
        if random.random() > COMMENT_PROBABILITY:
            continue
        
        # Number of comments per task
        num_comments = random.randint(COMMENTS_PER_TASK[0], COMMENTS_PER_TASK[1])
        
        # Comments created after task creation
        task_created = task['created_at']
        if isinstance(task_created, str):
            try:
                from dateutil.parser import parse
                task_created = parse(task_created)
            except:
                from datetime import datetime
                task_created = datetime.now()
        
        for i in range(num_comments):
            comment_id = str(uuid.uuid4())
            
            # Comment created after task, distributed over time
            days_after = random.randint(0, min(30, (datetime.now() - task_created).days))
            created_at = task_created + timedelta(days=days_after, hours=random.randint(0, 23))
            
            # Comment author: task assignee (40%), random team member (60%)
            if task['task_id'] in task_assignees and random.random() < 0.4:
                user_id = task_assignees[task['task_id']]
            else:
                user_id = random.choice(user_ids)
            
            # Generate comment text
            comment_text = generate_comment_text(task['name'], use_llm=False)
            
            comment = {
                'comment_id': comment_id,
                'task_id': task['task_id'],
                'user_id': user_id,
                'text': comment_text,
                'created_at': created_at
            }
            
            comments.append(comment)
            
            # Insert comment
            db.execute(
                """INSERT INTO comments (comment_id, task_id, user_id, text, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (comment['comment_id'], comment['task_id'], comment['user_id'],
                 comment['text'], comment['created_at'])
            )
    
    logger.info(f"Generated {len(comments)} comments")
    return comments

