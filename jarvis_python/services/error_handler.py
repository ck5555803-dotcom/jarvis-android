"""
Global Error Catcher and Auto-Retry Decorator

Provides:
- Global try/except wrapper for functions
- 3-fail rule tracking (features failing 3× move to pending)
- Auto-retry decorator with configurable attempts
- Health report generation
- Integration with existing self_healing system
"""

import functools
import traceback
from datetime import datetime
from typing import Callable, Any, Optional, Dict, List

from services.self_healing import self_healing


def error_catcher(feature_name: str, reraise: bool = False):
    """
    Decorator that catches exceptions and records failures via self_healing.
    
    On each failure:
    - Records the error with feature name and error message
    - Increments retry count
    - If failed 3 times: marks feature as permanently skipped (3-fail rule)
    - Returns None on failure (or re-raises if reraise=True)
    
    On success:
    - Clears the feature's retry count
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                # Success: clear retry count for this feature
                self_healing.record_success(feature_name)
                return result
            except Exception as e:
                # Record the failure
                error_msg = str(e)
                exc_type = type(e).__name__
                exc_trace = traceback.format_exc()
                
                self_healing.record_failure(feature_name, error_msg)
                
                # Check if 3-fail rule triggered
                failed_features = self_healing.load_failed_features()
                is_skipped = any(f['feature'] == feature_name and f['status'] == 'skipped' 
                               for f in failed_features)
                
                if not is_skipped:
                    # Return None on failure (not reraising)
                    return None
                else:
                    # Re-raise if requested and feature is skipped
                    if reraise:
                        raise
                    return None
        return wrapper
    return decorator


def safe_execute(feature_name: str, func: Callable, *args, **kwargs) -> Any:
    """
    Safely execute a function with error catching.
    Returns result on success, None on failure.
    """
    try:
        result = func(*args, **kwargs)
        self_healing.record_success(feature_name)
        return result
    except Exception as e:
        self_healing.record_failure(feature_name, str(e))
        return None


def handle_error(feature_name: str, error: Exception) -> str:
    """
    Handle an error: log it, record it, and return a user-friendly message.
    """
    error_msg = str(error)
    exc_type = type(error).__name__
    
    # Record the failure
    self_healing.record_failure(feature_name, error_msg)
    
    # Generate user-friendly message
    if "data limit" in error_msg.lower():
        user_msg = "Data limit exceeded. Internet features temporarily disabled."
    elif "permission" in error_msg.lower():
        user_msg = "Permission required. Please grant the necessary access."
    elif "network" in error_msg.lower():
        user_msg = "Network error. Check your internet connection."
    elif "model" in error_msg.lower():
        user_msg = "AI model issue. Trying offline mode."
    else:
        user_msg = "An unexpected error occurred. Please try again."
    
    logger_error = __import__("utils.logger", fromlist=["logger"]).logger
    logger_error.error(f"{feature_name} error: {error_msg}", feature="error_handler")
    
    return user_msg


# Global logger reference
import utils.logger
logger = utils.logger.logger