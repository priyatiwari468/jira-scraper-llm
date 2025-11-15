"""Utility functions for logging and error handling."""

import logging
from functools import wraps
from typing import Callable, Any
import time


def retry_on_exception(max_attempts: int = 3, delay: float = 1.0, 
                       backoff: float = 2.0, exceptions: tuple = (Exception,)):
    """
    Decorator for retrying functions on exception.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff: Backoff multiplier for delay
        exceptions: Tuple of exception types to catch
        
    Returns:
        Decorated function
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            attempt = 0
            current_delay = delay
            
            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    attempt += 1
                    if attempt >= max_attempts:
                        raise
                    
                    logging.warning(
                        f"{func.__name__} failed (attempt {attempt}/{max_attempts}): {e}. "
                        f"Retrying in {current_delay}s..."
                    )
                    time.sleep(current_delay)
                    current_delay *= backoff
            
        return wrapper
    return decorator


def log_execution_time(func: Callable) -> Callable:
    """
    Decorator to log function execution time.
    
    Args:
        func: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        logger = logging.getLogger(func.__module__)
        
        logger.debug(f"Starting {func.__name__}")
        result = func(*args, **kwargs)
        
        elapsed = time.time() - start_time
        logger.debug(f"Completed {func.__name__} in {elapsed:.2f}s")
        
        return result
    
    return wrapper
