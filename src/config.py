"""
Configuration settings for the Asana seed data generator.
All settings can be overridden via environment variables.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Organization Configuration
ORGANIZATION_SIZE = int(os.getenv('ORGANIZATION_SIZE', '7500'))  # 5000-10000 employees
ORGANIZATION_NAME = os.getenv('ORGANIZATION_NAME', 'TechFlow Solutions')
ORGANIZATION_DOMAIN = os.getenv('ORGANIZATION_DOMAIN', 'techflow.io')

# Temporal Configuration
DATE_RANGE_MONTHS = int(os.getenv('DATE_RANGE_MONTHS', '6'))  # Historical data range

# Team Configuration
MIN_TEAM_SIZE = 5
MAX_TEAM_SIZE = 50
AVG_TEAM_SIZE = 15
NUM_TEAMS = max(10, ORGANIZATION_SIZE // AVG_TEAM_SIZE)

# Project Configuration
PROJECTS_PER_TEAM = (3, 8)  # Min and max projects per team
PROJECT_TYPES = ['product_development', 'marketing', 'operations']
PROJECT_TYPE_DISTRIBUTION = {
    'product_development': 0.50,  # 50% engineering/product
    'marketing': 0.30,            # 30% marketing
    'operations': 0.20            # 20% operations
}

# Task Configuration
TASKS_PER_PROJECT = (20, 150)  # Min and max tasks per project
SUBTASK_RATIO = 0.25  # 25% of tasks have subtasks
SUBTASKS_PER_TASK = (2, 5)  # Min and max subtasks per parent task

# Task Completion Rates by Project Type (based on Asana benchmarks)
TASK_COMPLETION_RATES = {
    'product_development': 0.75,  # Sprint projects: 70-85%
    'marketing': 0.60,            # Marketing campaigns: 60-70%
    'operations': 0.45            # Ongoing operations: 40-50%
}

# Assignment Configuration
UNASSIGNED_TASK_RATE = 0.15  # 15% of tasks unassigned (Asana benchmark)

# Due Date Distribution
DUE_DATE_DISTRIBUTION = {
    'within_week': 0.25,      # 25% within 1 week
    'within_month': 0.40,     # 40% within 1 month
    'within_quarter': 0.20,   # 20% 1-3 months out
    'no_due_date': 0.10,      # 10% no due date
    'overdue': 0.05           # 5% overdue
}

# Comments Configuration
COMMENTS_PER_TASK = (0, 8)  # Min and max comments per task
COMMENT_PROBABILITY = 0.60  # 60% of tasks have at least one comment

# Tags Configuration
TAGS_PER_ORGANIZATION = 30
TAGS_PER_TASK = (0, 3)  # Min and max tags per task
TAG_PROBABILITY = 0.40  # 40% of tasks have tags

# Custom Fields Configuration
CUSTOM_FIELDS_PER_PROJECT = (0, 5)  # Min and max custom fields per project
CUSTOM_FIELD_PROBABILITY = 0.50  # 50% of projects have custom fields

# LLM Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
LLM_MODEL = 'gpt-3.5-turbo'
LLM_TEMPERATURE = float(os.getenv('LLM_TEMPERATURE', '0.8'))
LLM_MAX_TOKENS = 500

# Database Configuration
DATABASE_PATH = 'output/asana_simulation.sqlite'
SCHEMA_PATH = 'schema.sql'

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = 'logs/generator.log'

# Temporal Patterns
CREATION_PATTERN_WEEKDAY = {
    'Monday': 0.25,
    'Tuesday': 0.25,
    'Wednesday': 0.20,
    'Thursday': 0.15,
    'Friday': 0.10,
    'Saturday': 0.03,
    'Sunday': 0.02
}

# Task Name Patterns by Project Type
TASK_NAME_PATTERNS = {
    'product_development': [
        '[Component] - [Action] - [Detail]',
        'Implement [Feature]',
        'Fix [Bug] in [Component]',
        'Refactor [Module]',
        'Add [Feature] to [Component]'
    ],
    'marketing': [
        '[Campaign] - [Deliverable]',
        'Create [Content] for [Channel]',
        'Launch [Campaign]',
        'Analyze [Metric] for [Campaign]',
        'Design [Asset] for [Purpose]'
    ],
    'operations': [
        'Process [Action] for [Entity]',
        'Review [Document/Process]',
        'Update [System/Process]',
        'Coordinate [Activity]',
        'Audit [Area]'
    ]
}

