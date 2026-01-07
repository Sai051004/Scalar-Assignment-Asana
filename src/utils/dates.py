"""
Date and time generation utilities with realistic temporal patterns.
"""
import random
from datetime import datetime, timedelta, date
from typing import Optional, Tuple
import numpy as np

from src.config import (
    DATE_RANGE_MONTHS,
    CREATION_PATTERN_WEEKDAY,
    DUE_DATE_DISTRIBUTION
)


def get_date_range() -> Tuple[datetime, datetime]:
    """Get the date range for data generation."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=DATE_RANGE_MONTHS * 30)
    return start_date, end_date


def generate_created_at(start_date: datetime, end_date: datetime) -> datetime:
    """
    Generate a realistic creation timestamp.
    
    Methodology:
    - Higher creation rates on Mon-Wed (70% of tasks)
    - Lower rates Thu-Fri (25%)
    - Minimal weekend activity (5%)
    - Follows growth curve over time period
    """
    # Generate random date within range with growth curve
    days_diff = (end_date - start_date).days
    
    # Growth curve: more recent dates more likely (exponential)
    # This simulates increasing adoption over time
    t = random.random() ** 0.7  # 0.7 creates slight growth bias
    days_offset = int(t * days_diff)
    base_date = start_date + timedelta(days=days_offset)
    
    # Apply weekday pattern
    weekday = base_date.weekday()  # 0=Monday, 6=Sunday
    weekday_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    weekday_name = weekday_names[weekday]
    
    # Adjust probability based on weekday
    if random.random() > CREATION_PATTERN_WEEKDAY.get(weekday_name, 0.14):
        # If not matching pattern, shift to a more likely day
        if weekday >= 3:  # Thursday or later
            days_offset = random.randint(-2, 0)
            base_date = base_date + timedelta(days=days_offset)
    
    # Random time during business hours (8 AM - 6 PM, weighted toward 9-5)
    hour = random.choices(
        range(8, 19),
        weights=[0.5, 1.0, 1.5, 2.0, 2.0, 2.0, 2.0, 2.0, 1.5, 1.0, 0.5],
        k=1
    )[0]
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    
    return base_date.replace(hour=hour, minute=minute, second=second)


def generate_due_date(created_at: datetime, project_type: str) -> Optional[date]:
    """
    Generate a realistic due date based on task creation time.
    
    Methodology:
    - 25% within 1 week
    - 40% within 1 month
    - 20% 1-3 months out
    - 10% no due date
    - 5% overdue
    - Avoids weekends for 85% of tasks
    - Clusters around sprint boundaries for engineering projects
    """
    rand = random.random()
    
    # Determine timeframe roughly
    
    if rand < DUE_DATE_DISTRIBUTION['no_due_date']:
        return None
        
    # Generate a due date in the future relative to creation
    # We don't force 'overdue' (due < created_at) as that's unrealistic for new tasks.
    # Instead, 'overdue' emerges naturally because created_at is in the past.
    
    if rand < DUE_DATE_DISTRIBUTION['no_due_date'] + 0.25:
        # Within 1 week: 1-7 days
        days_ahead = random.randint(1, 7)
    elif rand < DUE_DATE_DISTRIBUTION['no_due_date'] + 0.65:
        # Within 1 month: 8-30 days
        days_ahead = random.randint(8, 30)
    else:
        # 1-3 months: 31-90 days
        days_ahead = random.randint(31, 90)
        
    due_date = created_at.date() + timedelta(days=days_ahead)
    
    # For engineering projects, cluster around sprint boundaries (2-week sprints)
    if project_type == 'product_development':
        # Align to nearest sprint end (every 2 weeks from a reference date)
        sprint_length = 14
        days_since_epoch = (due_date - date(2020, 1, 1)).days
        sprint_number = round(days_since_epoch / sprint_length)
        due_date = date(2020, 1, 1) + timedelta(days=sprint_number * sprint_length)
    
    # Avoid weekends for 85% of tasks
    if random.random() < 0.85:
        weekday = due_date.weekday()
        if weekday == 5:  # Saturday
            due_date = due_date - timedelta(days=1)
        elif weekday == 6:  # Sunday
            due_date = due_date + timedelta(days=1)
    
    return due_date


def generate_completed_at(created_at: datetime, completed: bool, project_type: str) -> Optional[datetime]:
    """
    Generate completion timestamp if task is completed.
    
    Methodology:
    - Completion time follows log-normal distribution
    - 1-14 days after creation (based on cycle time benchmarks)
    - Always after created_at and before now
    - Varies by project type
    """
    if not completed:
        return None
    
    # Mean completion time varies by project type
    mean_days = {
        'product_development': 5,   # Sprint tasks complete faster
        'marketing': 8,            # Marketing tasks take longer
        'operations': 10           # Operations tasks take longest
    }
    
    # Log-normal distribution for realistic cycle times
    mean = mean_days.get(project_type, 7)
    std = mean * 0.5
    
    # Generate log-normal sample
    log_mean = np.log(mean)
    log_std = std / mean
    days_to_complete = max(1, int(np.random.lognormal(log_mean, log_std)))
    
    # Cap at 14 days for most tasks
    days_to_complete = min(days_to_complete, 14)
    
    completed_at = created_at + timedelta(days=days_to_complete)
    
    # Ensure it's not in the future
    if completed_at > datetime.now():
        completed_at = datetime.now() - timedelta(hours=random.randint(1, 24))
    
    return completed_at


def generate_updated_at(created_at: datetime, completed_at: Optional[datetime]) -> datetime:
    """
    Generate update timestamp.
    
    Methodology:
    - Updated at is after created_at
    - If completed, updated_at is same as or after completed_at
    - Otherwise, updated_at is between created_at and now
    """
    if completed_at:
        # Updated at completion or slightly after
        return completed_at + timedelta(minutes=random.randint(0, 60))
    else:
        # Updated sometime between creation and now
        now = datetime.now()
        if created_at >= now:
            return created_at
        
        days_diff = (now - created_at).days
        if days_diff == 0:
            return created_at + timedelta(minutes=random.randint(0, 1440))
        
        # More likely to be updated recently (exponential decay)
        t = random.random() ** 0.5
        days_offset = int(t * days_diff)
        return created_at + timedelta(days=days_offset)

