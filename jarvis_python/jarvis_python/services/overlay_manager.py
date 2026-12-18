"""
Overlay Manager Module

Manages the overlay for error catching and doctor page functionality.
Part of Phase 1 - Self-Healing System + Jarvis Doctor.
"""

import os
from utils.logger import logger_info, logger_error


class OverlayManager:
    """Manages overlay for error tracking and doctor page"""
    
    def __init__(self):
        self.enabled = False
    
    def enable(self):
        """Enable overlay for error catching"""
        self.enabled = True
        logger_info("Overlay enabled - Error catching active", "overlay_manager")
    
    def disable(self):
        """Disable overlay"""
        self.enabled = False
        logger_info("Overlay disabled", "overlay_manager")
    
    def is_enabled(self):
        """Check if overlay is enabled"""
        return self.enabled
    
    def record_overlay_error(self, feature, error, detail=""):
        """Record error via overlay system"""
        from services.self_healing import self_healing
        self_healing.record_failure(feature, error, detail)


# Global overlay manager instance
overlay_manager = OverlayManager()