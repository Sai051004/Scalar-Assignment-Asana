"""
Generator for Attachments.
"""
import uuid
import logging
import random
from typing import List
from datetime import datetime, timedelta

from src.models.database import Database
from src.config import ORGANIZATION_SIZE

logger = logging.getLogger(__name__)

# Common file types and names based on real Asana usage
FILE_TYPES = {
    'document': ['.pdf', '.doc', '.docx', '.txt', '.md'],
    'spreadsheet': ['.xls', '.xlsx', '.csv'],
    'image': ['.png', '.jpg', '.jpeg', '.gif', '.svg'],
    'design': ['.fig', '.sketch', '.psd', '.ai'],
    'code': ['.zip', '.tar', '.gz'],
    'presentation': ['.ppt', '.pptx', '.key']
}

FILE_NAMES = {
    'document': ['Design Spec', 'Requirements', 'Meeting Notes', 'Proposal', 'Report', 'Documentation'],
    'spreadsheet': ['Budget', 'Timeline', 'Data Export', 'Analysis', 'Tracking Sheet'],
    'image': ['Screenshot', 'Mockup', 'Wireframe', 'Diagram', 'Chart', 'Logo'],
    'design': ['Design File', 'Mockup', 'Prototype', 'Assets'],
    'code': ['Source Code', 'Archive', 'Backup'],
    'presentation': ['Deck', 'Presentation', 'Pitch', 'Overview']
}

# File size ranges (in bytes)
FILE_SIZE_RANGES = {
    'document': (50000, 5000000),      # 50KB - 5MB
    'spreadsheet': (100000, 10000000),  # 100KB - 10MB
    'image': (100000, 5000000),        # 100KB - 5MB
    'design': (500000, 50000000),       # 500KB - 50MB
    'code': (1000000, 100000000),      # 1MB - 100MB
    'presentation': (500000, 20000000)  # 500KB - 20MB
}


def generate_attachment_name(file_category: str) -> str:
    """Generate realistic attachment name."""
    base_names = FILE_NAMES.get(file_category, FILE_NAMES['document'])
    base_name = random.choice(base_names)
    
    # Add version numbers or dates sometimes
    if random.random() < 0.3:
        version = random.choice(['v1', 'v2', 'final', 'draft', 'revised'])
        return f"{base_name} - {version}"
    
    return base_name


def generate_attachments(db: Database, tasks: List[dict]) -> List[dict]:
    """
    Generate attachments for tasks.
    
    Methodology:
    - 20-30% of tasks have attachments (realistic rate)
    - 1-3 attachments per task
    - File types distributed: documents (40%), images (25%), spreadsheets (15%), designs (10%), code (5%), presentations (5%)
    - File sizes follow realistic distributions
    - Attachments created after task creation
    """
    logger.info("Generating attachments...")
    
    attachments = []
    
    # File category distribution
    file_categories = random.choices(
        ['document', 'image', 'spreadsheet', 'design', 'code', 'presentation'],
        weights=[0.40, 0.25, 0.15, 0.10, 0.05, 0.05],
        k=len(tasks)
    )
    
    # 25% of tasks have attachments
    tasks_with_attachments = random.sample(tasks, int(len(tasks) * 0.25))
    
    for task in tasks_with_attachments:
        # 1-3 attachments per task
        num_attachments = random.randint(1, 3)
        
        # Get file category
        file_category = random.choice(['document', 'image', 'spreadsheet', 'design', 'code', 'presentation'])
        
        for i in range(num_attachments):
            attachment_id = str(uuid.uuid4())
            
            # Generate file name
            file_name = generate_attachment_name(file_category)
            file_ext = random.choice(FILE_TYPES.get(file_category, FILE_TYPES['document']))
            full_name = f"{file_name}{file_ext}"
            
            # Generate file size
            size_range = FILE_SIZE_RANGES.get(file_category, FILE_SIZE_RANGES['document'])
            file_size = random.randint(size_range[0], size_range[1])
            
            # Attachment created after task creation
            task_created = task['created_at']
            if isinstance(task_created, str):
                try:
                    from dateutil.parser import parse
                    task_created = parse(task_created)
                except:
                    task_created = datetime.now()
            
            # Attachments added within 0-7 days of task creation
            days_after = random.randint(0, 7)
            created_at = task_created + timedelta(days=days_after, hours=random.randint(0, 23))
            
            attachment = {
                'attachment_id': attachment_id,
                'task_id': task['task_id'],
                'name': full_name,
                'file_type': file_ext,
                'file_size': file_size,
                'created_at': created_at
            }
            
            attachments.append(attachment)
            
            # Insert attachment
            db.execute(
                """INSERT INTO attachments (attachment_id, task_id, name, file_type, file_size, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (attachment['attachment_id'], attachment['task_id'], attachment['name'],
                 attachment['file_type'], attachment['file_size'], attachment['created_at'])
            )
    
    logger.info(f"Generated {len(attachments)} attachments")
    return attachments

