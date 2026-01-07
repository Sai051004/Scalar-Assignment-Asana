"""
Generator for Custom Fields and Custom Field Values.
"""
import uuid
import logging
import random
from typing import List
from datetime import datetime

from src.models.database import Database
from src.config import CUSTOM_FIELDS_PER_PROJECT, CUSTOM_FIELD_PROBABILITY

logger = logging.getLogger(__name__)

# Custom field definitions by project type
CUSTOM_FIELD_TEMPLATES = {
    'product_development': [
        {'name': 'Priority', 'type': 'enum', 'options': ['Low', 'Medium', 'High', 'Critical']},
        {'name': 'Effort', 'type': 'enum', 'options': ['XS', 'S', 'M', 'L', 'XL']},
        {'name': 'Sprint', 'type': 'text'},
        {'name': 'Epic', 'type': 'text'},
        {'name': 'Story Points', 'type': 'number'},
    ],
    'marketing': [
        {'name': 'Campaign', 'type': 'text'},
        {'name': 'Channel', 'type': 'enum', 'options': ['Email', 'Social', 'Web', 'Paid Ads']},
        {'name': 'Target Audience', 'type': 'text'},
        {'name': 'Budget', 'type': 'number'},
        {'name': 'Status', 'type': 'enum', 'options': ['Draft', 'Review', 'Approved', 'Published']},
    ],
    'operations': [
        {'name': 'Department', 'type': 'enum', 'options': ['HR', 'Finance', 'Legal', 'IT', 'Facilities']},
        {'name': 'Cost Center', 'type': 'text'},
        {'name': 'Approver', 'type': 'user'},
        {'name': 'Due Quarter', 'type': 'enum', 'options': ['Q1', 'Q2', 'Q3', 'Q4']},
        {'name': 'Budget Amount', 'type': 'number'},
    ]
}


def generate_custom_fields(db: Database, projects: List[dict], users: List[dict]) -> List[dict]:
    """
    Generate custom field definitions and values for projects.
    
    Methodology:
    - 50% of projects have custom fields
    - 0-5 custom fields per project
    - Field types: text, number, enum, date, user
    - Values assigned to tasks based on field type
    """
    logger.info("Generating custom fields...")
    
    custom_fields = []
    custom_field_values = []
    user_ids = [u['user_id'] for u in users]
    
    for project in projects:
        # 50% of projects have custom fields
        if random.random() > CUSTOM_FIELD_PROBABILITY:
            continue
        
        project_type = project['project_type']
        project_id = project['project_id']
        
        # Number of custom fields
        num_fields = random.randint(CUSTOM_FIELDS_PER_PROJECT[0], CUSTOM_FIELDS_PER_PROJECT[1])
        
        # Get templates for this project type
        templates = CUSTOM_FIELD_TEMPLATES.get(project_type, CUSTOM_FIELD_TEMPLATES['product_development'])
        
        # Select fields from templates
        selected_templates = random.sample(templates, min(num_fields, len(templates)))
        
        for template in selected_templates:
            field_id = str(uuid.uuid4())
            field_name = template['name']
            field_type = template['type']
            enum_options = None
            
            if field_type == 'enum':
                enum_options = str(template.get('options', []))
            
            created_at = project['created_at']
            if isinstance(created_at, str):
                try:
                    from dateutil.parser import parse
                    created_at = parse(created_at)
                except:
                    from datetime import datetime
                    created_at = datetime.now()
            
            field = {
                'field_id': field_id,
                'project_id': project_id,
                'name': field_name,
                'field_type': field_type,
                'enum_options': enum_options,
                'created_at': created_at
            }
            
            custom_fields.append(field)
            
            # Insert custom field definition
            db.execute(
                """INSERT INTO custom_field_definitions (field_id, project_id, name, field_type, enum_options, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (field['field_id'], field['project_id'], field['name'], field['field_type'],
                 field['enum_options'], field['created_at'])
            )
            
            # Generate values for tasks in this project
            tasks = db.execute(
                "SELECT task_id FROM tasks WHERE project_id = ?",
                (project_id,)
            ).fetchall()
            
            # Assign values to 60-80% of tasks
            tasks_with_values = random.sample(tasks, int(len(tasks) * random.uniform(0.6, 0.8)))
            
            for task_row in tasks_with_values:
                task_id = task_row['task_id']
                value_id = str(uuid.uuid4())
                
                # Generate value based on field type
                value_text = None
                value_number = None
                value_date = None
                value_user_id = None
                
                if field_type == 'text':
                    value_text = random.choice(['Value 1', 'Value 2', 'Value 3', 'Custom Text'])
                elif field_type == 'number':
                    value_number = random.randint(1, 100)
                elif field_type == 'enum':
                    options = template.get('options', [])
                    if options:
                        value_text = random.choice(options)
                elif field_type == 'date':
                    from datetime import timedelta
                    value_date = datetime.now().date() + timedelta(days=random.randint(-30, 90))
                elif field_type == 'user':
                    value_user_id = random.choice(user_ids)
                
                created_at_value = datetime.now()
                
                value = {
                    'value_id': value_id,
                    'task_id': task_id,
                    'field_id': field_id,
                    'value_text': value_text,
                    'value_number': value_number,
                    'value_date': value_date,
                    'value_user_id': value_user_id,
                    'created_at': created_at_value,
                    'updated_at': created_at_value
                }
                
                custom_field_values.append(value)
                
                # Insert custom field value
                db.execute(
                    """INSERT INTO custom_field_values (value_id, task_id, field_id, value_text, value_number,
                       value_date, value_user_id, created_at, updated_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (value['value_id'], value['task_id'], value['field_id'], value['value_text'],
                     value['value_number'], value['value_date'], value['value_user_id'],
                     value['created_at'], value['updated_at'])
                )
    
    logger.info(f"Generated {len(custom_fields)} custom field definitions and {len(custom_field_values)} values")
    return custom_fields, custom_field_values

