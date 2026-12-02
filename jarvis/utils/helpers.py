#!/usr/bin/env python3
"""Helper utilities for Jarvis"""
import os
import platform
from pathlib import Path

def is_android() -> bool:
    return platform.system() == 'Android' or 'ANDROID_ROOT' in os.environ

def format_file_size(size_bytes: int) -> str:
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

def safe_makedirs(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception:
        return False

def get_android_version() -> str:
    if is_android():
        try:
            from jnius import autoclass
            Build = autoclass('android.os.Build')
            return Build.VERSION.RELEASE
        except Exception:
            return "Unknown"
    return "N/A (Desktop)"