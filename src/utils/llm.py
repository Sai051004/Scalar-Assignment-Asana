"""
LLM API utilities for generating realistic text content.
"""
import os
import logging
import time
from typing import List, Optional
import openai
from openai import OpenAI

from src.config import OPENAI_API_KEY, LLM_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS

logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = None
try:
    if OPENAI_API_KEY:
        client = OpenAI(api_key=OPENAI_API_KEY)
except Exception as e:
    logger.warning(f"Failed to initialize OpenAI client: {e}")
    client = None


def generate_text(prompt: str, temperature: float = None, max_tokens: int = None, 
                  few_shot_examples: Optional[List[str]] = None) -> str:
    """
    Generate text using OpenAI API.
    
    Args:
        prompt: The prompt template
        temperature: Sampling temperature (defaults to config)
        max_tokens: Maximum tokens to generate (defaults to config)
        few_shot_examples: Optional few-shot examples
        
    Returns:
        Generated text
    """
    if not client:
        # Raise error to trigger fallback in caller
        raise ValueError("OpenAI API key not set")
    
    if temperature is None:
        temperature = LLM_TEMPERATURE
    if max_tokens is None:
        max_tokens = LLM_MAX_TOKENS
    
    # Build messages
    messages = []
    if few_shot_examples:
        for example in few_shot_examples:
            messages.append({"role": "user", "content": example})
            messages.append({"role": "assistant", "content": "..."})
    
    messages.append({"role": "user", "content": prompt})
    
    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        generated_text = response.choices[0].message.content.strip()
        
        # Rate limiting: small delay
        time.sleep(0.1)
        
        return generated_text
    except Exception as e:
        logger.error(f"Error generating text with LLM: {e}")
        return "[LLM generation failed]"


def generate_batch(prompts: List[str], batch_size: int = 10) -> List[str]:
    """
    Generate text for multiple prompts with batching and rate limiting.
    
    Args:
        prompts: List of prompts
        batch_size: Number of prompts to process before delay
        
    Returns:
        List of generated texts
    """
    results = []
    for i, prompt in enumerate(prompts):
        result = generate_text(prompt)
        results.append(result)
        
        # Rate limiting: longer delay every batch_size requests
        if (i + 1) % batch_size == 0:
            time.sleep(1)
    
    return results

