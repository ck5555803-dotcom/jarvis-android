"""
Configuration and Settings Module

Handles app settings, constants, and configuration management.
Includes data limit management for 5GB RAM target phone.
"""

import json
import os
from datetime import datetime, date
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class Settings:
    """Central settings manager for Jarvis - optimized for 5GB RAM target"""
    
    def __init__(self):
        self.settings_file = "data/settings.json"
        self.default_settings = {
            "app_name": "Jarvis",
            "version": "1.0.0",
            "developer": "User",
            "language": "hindi_english",  # Hindi + English mix
            "voice_mode": "on",
            "chat_mode": "on",
            "auto_response": True,
            "data_limit_enabled": True,
            "daily_data_limit_mb": 1024,  # 1GB default for Jarvis (5GB RAM target)
            "kajal_daily_limit_mb": 512,  # 512MB default for Kajal
            "current_data_used_mb": 0,
            "last_data_reset_date": date.today().isoformat(),
            "data_saver_mode": False,
            "battery_optimization": True,
            "background_service_enabled": True,
            "overlay_enabled": True,
            "tts_voice": "default",
            "tts_rate": 1.0,
            "tts_pitch": 1.0,
            "theme": "dark",
            "notification_enabled": True,
            "logging_enabled": True,
            "self_healing_enabled": True,
            "auto_retry_enabled": True,
            "retry_count": 3,
            "retry_delay": 2,
            "code_word": "jarvis123",
            "guide_code_word": "jarvis123",
            "permissions": {
                "record_audio": False,
                "read_phone_state": False,
                "internet": False,
                "storage": False,
                "location": False,
                "install_packages": False
            },
            "features": {
                "emergency_ai": True,
                "pen_drive_backup": False,
                "background_chat": False,
                "music_player": False,
                "news_alerts": False,
                "navigation": False,
                "translator": False,
                "weather": False
            }
        }
        self.settings = self.load_settings()
    
    def load_settings(self) -> Dict[str, Any]:
        """Load settings from file or use defaults"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    for key, value in self.default_settings.items():
                        if key not in loaded_settings:
                            loaded_settings[key] = value
                    return loaded_settings
        except Exception as e:
            logger_error(f"Error loading settings: {e}", "settings")
        return self.default_settings.copy()
    
    def save_settings(self) -> bool:
        """Save settings to file"""
        try:
            os.makedirs(os.path.dirname(self.settings_file), exist_ok=True)
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            logger_error(f"Error saving settings: {e}", "settings")
            return False
    
    def get(self, key: str, default=None) -> Any:
        """Get setting value"""
        return self.settings.get(key, default)
    
    def set(self, key: str, value: Any) -> bool:
        """Set setting value"""
        try:
            self.settings[key] = value
            return self.save_settings()
        except Exception as e:
            logger_error(f"Error setting {key}: {e}", "settings")
            return False
    
    def reset_to_defaults(self) -> bool:
        """Reset all settings to defaults"""
        try:
            self.settings = self.default_settings.copy()
            return self.save_settings()
        except Exception as e:
            logger_error(f"Error resetting settings: {e}", "settings")
            return False
    
    def get_data_usage(self) -> Dict[str, Any]:
        """Get current data usage info"""
        today = date.today().isoformat()
        
        # Reset if date changed
        if self.settings.get('last_data_reset_date') != today:
            self.settings['current_data_used_mb'] = 0
            self.settings['last_data_reset_date'] = today
            self.save_settings()
        
        return {
            "used_mb": self.settings.get('current_data_used_mb', 0),
            "limit_mb": self.settings.get('daily_data_limit_mb', 1024),
            "remaining_mb": self.settings.get('daily_data_limit_mb', 1024) - self.settings.get('current_data_used_mb', 0),
            "percentage": round((self.settings.get('current_data_used_mb', 0) / self.settings.get('daily_data_limit_mb', 1024)) * 100, 2)
        }
    
    def update_data_usage(self, amount_mb: float) -> bool:
        """Update data usage by amount"""
        try:
            self.settings['current_data_used_mb'] = self.settings.get('current_data_used_mb', 0) + amount_mb
            return self.save_settings()
        except Exception as e:
            logger_error(f"Error updating data usage: {e}", "settings")
            return False
    
    def reset_data_usage(self) -> bool:
        """Reset daily data usage"""
        try:
            self.settings['current_data_used_mb'] = 0
            self.settings['last_data_reset_date'] = date.today().isoformat()
            return self.save_settings()
        except Exception as e:
            logger_error(f"Error resetting data usage: {e}", "settings")
            return False
    
    def get_remaining_data_percent(self) -> float:
        """Get remaining data percentage"""
        usage = self.get_data_usage()
        return usage['percentage']


# Global settings instance
settings = Settings()