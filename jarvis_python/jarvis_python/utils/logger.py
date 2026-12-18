"""
Logger Module

Handles logging for Jarvis - both desktop and Android.
Log format includes time, feature name, and messages.
"""

import os
import json
from datetime import datetime


def log_info(msg: str, feature: str):
    """Log info message"""
    entry = {
        "t": datetime.now().isoformat(),
        "level": "INFO",
        "feature": feature,
        "message": str(msg)
    }
    _write_log("data/log.json", entry)


def log_error(msg: str, feature: str):
    """Log error message"""
    entry = {
        "t": datetime.now().isoformat(),
        "level": "ERROR",
        "feature": feature,
        "message": str(msg)
    }
    _write_log("data/error_log.json", entry)


def log_warning(msg: str, feature: str):
    """Log warning message"""
    entry = {
        "t": datetime.now().isoformat(),
        "level": "WARNING",
        "feature": feature,
        "message": str(msg)
    }
    _write_log("data/warning_log.json", entry)


def _write_log(file_path: str, entry: dict):
    """Write log entry to file"""
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Load existing logs
        entries = []
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                try:
                    entries = json.load(f)
                except json.JSONDecodeError:
                    entries = []
        
        # Append new entry
        entries.append(entry)
        
        # Keep only last 500 entries to prevent file too large
        if len(entries) > 500:
            entries = entries[-500:]
        
        # Write back
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(entries, f, ensure_ascii=False, indent=2)
    except Exception as e:
        # If logging fails, print to stderr
        print(f"Logger error: {e}")


# Initialize data directory on import
try:
    os.makedirs("data", exist_ok=True)
except Exception:
    pass