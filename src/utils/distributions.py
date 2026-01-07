"""
Statistical distribution utilities for realistic data generation.
"""
import random
import numpy as np
from typing import List, Any


def weighted_choice(choices: List[Any], weights: List[float]) -> Any:
    """Select an item from choices based on weights."""
    return random.choices(choices, weights=weights, k=1)[0]


def log_normal_sample(mean: float, std: float, min_val: float = 0, max_val: float = None) -> float:
    """Generate sample from log-normal distribution."""
    log_mean = np.log(mean)
    log_std = std / mean
    sample = np.random.lognormal(log_mean, log_std)
    
    if sample < min_val:
        sample = min_val
    if max_val and sample > max_val:
        sample = max_val
    
    return sample


def truncated_normal(mean: float, std: float, min_val: float, max_val: float) -> float:
    """Generate sample from truncated normal distribution."""
    while True:
        sample = np.random.normal(mean, std)
        if min_val <= sample <= max_val:
            return sample


def sample_from_range(min_val: int, max_val: int, distribution: str = 'uniform') -> int:
    """
    Sample integer from range with different distributions.
    
    Args:
        min_val: Minimum value
        max_val: Maximum value
        distribution: 'uniform', 'normal', 'exponential'
    """
    if min_val >= max_val:
        return min_val
    
    if distribution == 'uniform':
        return random.randint(min_val, max_val)
    elif distribution == 'normal':
        mean = (min_val + max_val) / 2
        std = (max_val - min_val) / 4
        return int(truncated_normal(mean, std, min_val, max_val))
    elif distribution == 'exponential':
        # Exponential decay: smaller values more likely
        t = random.random()
        return int(min_val + (max_val - min_val) * (1 - t ** 2))
    else:
        return random.randint(min_val, max_val)

