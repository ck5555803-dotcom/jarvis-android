"""
Android Core (pyjnius base)
Platform detection + activity/context access. Baaki Android calls:
device controls -> core/android_bridge.py, awaaz/service -> core/android_voice.py
"""

import sys
from typing import Optional
from utils.logger import logger


def _detect_android() -> bool:
    if sys.platform != "android":
        return False
    try:
        import jnius  # noqa: F401
        return True
    except Exception:
        return False


IS_ANDROID = _detect_android()

_cache = {}


def _cls(name: str):
    """Lazy autoclass cache (desktop par kabhi call nahi hota)."""
    if name not in _cache:
        from jnius import autoclass
        _cache[name] = autoclass(name)
    return _cache[name]


def get_activity():
    """Current Android activity (PythonActivity)"""
    if not IS_ANDROID:
        return None
    try:
        return _cls("org.kivy.android.PythonActivity").mActivity
    except Exception as e:
        logger.error(f"get_activity fail: {e}", feature="android_bridge")
        return None


def get_context():
    act = get_activity()
    return act.getApplicationContext() if act is not None else None


def toast(message: str) -> bool:
    """Chhota popup message dikhao"""
    if not IS_ANDROID:
        return False
    try:
        ctx = get_context()
        Toast = _cls("android.widget.Toast")
        Toast.makeText(ctx, str(message), Toast.LENGTH_SHORT).show()
        return True
    except Exception as e:
        logger.error(f"toast fail: {e}", feature="android_bridge")
        return False
