"""
Settings Screen Module
Configuration and settings page
Categories data: ui/settings_categories.py
"""

from copy import deepcopy
from typing import Dict, Any, List
from utils.logger import logger
from utils.permissions import permission_handler
from config.settings import settings
from config.data_limits import data_limit_manager
from ui.settings_categories import SETTINGS_CATEGORIES


class SettingsScreen:
    """Settings configuration page for Jarvis"""

    def __init__(self):
        self.settings_categories = deepcopy(SETTINGS_CATEGORIES)

    def load_permissions(self) -> List[Dict[str, Any]]:
        """Load permissions status"""
        permissions = []

        for perm in permission_handler.required_permissions:
            status = permission_handler.check_permission(perm)
            permissions.append({
                "name": perm,
                "display_name": self._get_permission_display_name(perm),
                "status": status,
                "granted": status
            })

        return permissions

    def _get_permission_display_name(self, permission: str) -> str:
        """Get display name for permission"""
        names = {
            "RECORD_AUDIO": "Microphone",
            "INTERNET": "Internet",
            "READ_PHONE_STATE": "Phone State",
            "WRITE_EXTERNAL_STORAGE": "Storage",
            "ACCESS_FINE_LOCATION": "Location",
            "REQUEST_INSTALL_PACKAGES": "Install Apps"
        }
        return names.get(permission, permission)

    def get_settings_categories(self) -> Dict[str, Any]:
        """Get all settings categories"""
        return self.settings_categories

    def get_current_settings(self) -> Dict[str, Any]:
        """Get current settings values"""
        return {
            "general": {
                "language": settings.get("language", "hindi_english"),
                "voice_mode": settings.get("voice_mode", True),
                "chat_mode": settings.get("chat_mode", True),
                "auto_response": settings.get("auto_response", True),
                "theme": settings.get("theme", "dark"),
                "notification_enabled": settings.get("notification_enabled", True),
                "logging_enabled": settings.get("logging_enabled", True),
                "self_healing_enabled": settings.get("self_healing_enabled", True),
                "auto_retry_enabled": settings.get("auto_retry_enabled", True)
            },
            "data": {
                "data_limit_enabled": settings.get("data_limit_enabled", True),
                "data_saver_mode": settings.get("data_saver_mode", False),
                "daily_data_limit_mb": settings.get("daily_data_limit_mb", 1024)
            },
            "audio": {
                "tts_voice": settings.get("tts_voice", "default"),
                "tts_rate": settings.get("tts_rate", 1.0),
                "tts_pitch": settings.get("tts_pitch", 1.0)
            },
            "features": settings.get("features", {}),
            "permissions": self.load_permissions(),
            "guide": {
                "code_word_set": len(settings.get("guide_code_word", "")) > 0,
                "code_word": settings.get("guide_code_word", "Not set")
            }
        }

    def update_setting(self, key: str, value: Any) -> bool:
        """Update a setting"""
        try:
            return settings.set(key, value)
        except Exception as e:
            logger.error(f"Failed to update setting {key}: {e}", feature="ui_settings_screen")
            return False

    def update_permissions(self, permission: str, granted: bool) -> bool:
        """Update permission status"""
        try:
            permission_handler.granted_permissions[permission] = granted
            return permission_handler.save_permissions()
        except Exception as e:
            logger.error(f"Failed to update permission {permission}: {e}", feature="ui_settings_screen")
            return False

    def set_guide_code_word(self, code_word: str) -> bool:
        """Set guide code word"""
        try:
            return settings.set("guide_code_word", code_word)
        except Exception as e:
            logger.error(f"Failed to set guide code word: {e}", feature="ui_settings_screen")
            return False

    def verify_guide_code_word(self, code_word: str) -> bool:
        """Verify guide code word"""
        return permission_handler.verify_guide_code_word(code_word)

    def get_data_limit_settings(self) -> Dict[str, Any]:
        """Get data limit settings"""
        limit_status = data_limit_manager.get_limit_status()
        return {
            "enabled": settings.get("data_limit_enabled", True),
            "current": limit_status['used_mb'],
            "limit": limit_status['limit_mb'],
            "remaining": limit_status['remaining_mb'],
            "percentage": limit_status['percentage']
        }

    def set_data_limit(self, limit_mb: int) -> bool:
        """Set data limit"""
        try:
            return data_limit_manager.set_daily_limit(limit_mb)
        except Exception as e:
            logger.error(f"Failed to set data limit: {e}", feature="ui_settings_screen")
            return False

    def get_guide_access_status(self) -> Dict[str, Any]:
        """Get guide access status"""
        return permission_handler.get_guide_access_status()

    def open_guide(self, code_word: str) -> bool:
        """Open guide with code word"""
        if permission_handler.verify_guide_code_word(code_word):
            return True
        return False


# Global settings screen instance
settings_screen = SettingsScreen()
