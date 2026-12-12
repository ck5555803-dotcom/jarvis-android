"""
Doctor Status Mixin
Data/memory/background/overlay/pending status getters
(doctor_screen.py se split).
"""

from typing import Dict, Any, List
from utils.logger import logger
from utils.file_manager import file_manager
from services.self_healing import self_healing
from services.background_service import background_service
from services.overlay_manager import overlay_manager
from models.memory import memory_manager


class DoctorStatusMixin:
    """Status getter methods DoctorScreen ke liye."""

    def get_data_limit_status(self) -> Dict[str, Any]:
        """Get data limit status"""
        try:
            from config.data_limits import data_limit_manager
            from config.settings import settings

            limit_status = data_limit_manager.get_limit_status()
            limit_mb = settings.get('daily_data_limit_mb', 1024)

            return {
                "enabled": settings.get('data_limit_enabled', True),
                "used_mb": limit_status['used_mb'],
                "limit_mb": limit_mb,
                "remaining_mb": limit_status['remaining_mb'],
                "percentage": limit_status['percentage'],
                "warning_threshold": 80,
                "limit_exceeded": limit_status['limit_exceeded']
            }
        except Exception as e:
            logger.error(f"Failed to get data limit status: {e}", feature="ui_doctor_screen")
            return {
                "enabled": False,
                "used_mb": 0,
                "limit_mb": 1024,
                "remaining_mb": 1024,
                "percentage": 0,
                "warning_threshold": 80,
                "limit_exceeded": False
            }

    def get_memory_status(self) -> Dict[str, Any]:
        """Get memory status"""
        try:
            return memory_manager.get_memory_summary()
        except Exception as e:
            logger.error(f"Failed to get memory status: {e}", feature="ui_doctor_screen")
            return {
                "total_entries": 0,
                "mistakes": 0,
                "learnings": 0
            }

    def get_background_service_status(self) -> Dict[str, Any]:
        """Get background service status"""
        try:
            return background_service.get_status_info()
        except Exception as e:
            logger.error(f"Failed to get background service status: {e}", feature="ui_doctor_screen")
            return {
                "status": "unknown",
                "running": False
            }

    def get_overlay_status(self) -> Dict[str, Any]:
        """Get overlay status"""
        try:
            return overlay_manager.get_overlay_info()
        except Exception as e:
            logger.error(f"Failed to get overlay status: {e}", feature="ui_doctor_screen")
            return {
                "enabled": False
            }

    def get_pending_features(self) -> List[Dict[str, Any]]:
        """Get list of pending features"""
        try:
            return self_healing.load_failed_features()
        except Exception as e:
            logger.error(f"Failed to get pending features: {e}", feature="ui_doctor_screen")
            return []

    def get_ai_suggestions(self) -> List[Dict[str, Any]]:
        """Get AI suggestions from file"""
        try:
            return file_manager.load_ai_suggestions()
        except Exception as e:
            logger.error(f"Failed to get AI suggestions: {e}", feature="ui_doctor_screen")
            return []

    def clear_ai_suggestions(self) -> bool:
        """Clear AI suggestions"""
        try:
            return file_manager.clear_ai_suggestions()
        except Exception as e:
            logger.error(f"Failed to clear AI suggestions: {e}", feature="ui_doctor_screen")
            return False
