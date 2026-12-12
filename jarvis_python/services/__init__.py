"""
Services Module
Background services, self-healing, overlay management
"""

from .background_service import BackgroundService, background_service
from .self_healing import SelfHealing, self_healing
from .overlay_manager import OverlayManager, overlay_manager

__all__ = ['BackgroundService', 'background_service', 'SelfHealing', 'self_healing', 'OverlayManager', 'overlay_manager']