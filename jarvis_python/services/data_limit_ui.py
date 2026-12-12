"""
Data Limit Manager UI Module
Internet data limit management with UI integration
Part 4 - INTERNET DATA LIMIT MANAGER
"""

from datetime import datetime, date
from typing import Dict, Any, List, Optional
from utils.logger import logger
from config.settings import settings
from config.data_limits import data_limit_manager


class DataLimitUI:
    """UI integration for data limit manager"""

    def __init__(self):
        self.daily_limit_mb = 1024  # Default 1GB
        self.jarvis_daily_limit_mb = 1024
        self.kajal_daily_limit_mb = 512  # 500MB default for Kajal
        self.data_saver_mode = False
        self.auto_reset_enabled = True
        self.last_reset_date = date.today().isoformat()

    def get_jarvis_data_status(self) -> Dict[str, Any]:
        """Get Jarvis data usage status"""
        try:
            limit_status = data_limit_manager.get_limit_status()

            return {
                "name": "Jarvis",
                "used_mb": limit_status['used_mb'],
                "limit_mb": limit_status['limit_mb'],
                "remaining_mb": limit_status['remaining_mb'],
                "percentage": limit_status['percentage'],
                "warning_threshold": 80,
                "limit_exceeded": limit_status['limit_exceeded'],
                "status": "warning" if limit_status['percentage'] >= 80 else ("exceeded" if limit_status['limit_exceeded'] else "ok"),
                "message": self._get_status_message(limit_status['percentage'])
            }
        except Exception as e:
            logger.error(f"Failed to get Jarvis data status: {e}", feature="data_limit_ui")
            return {
                "name": "Jarvis",
                "used_mb": 0,
                "limit_mb": 1024,
                "remaining_mb": 1024,
                "percentage": 0,
                "status": "unknown",
                "message": "Data status unknown"
            }

    def get_kajal_data_status(self) -> Dict[str, Any]:
        """Get Kajal data usage status"""
        try:
            # Kajal shares the same data tracker but with separate limit
            limit_status = data_limit_manager.get_limit_status()
            kajal_limit = settings.get('kajal_daily_limit_mb', 512)

            # Estimate Kajal usage (in real implementation, this would be tracked separately)
            kajal_used = limit_status['used_mb'] * 0.2  # Simulated 20% for Kajal

            return {
                "name": "Kajal",
                "used_mb": round(kajal_used, 2),
                "limit_mb": kajal_limit,
                "remaining_mb": max(0, round(kajal_limit - kajal_used, 2)),
                "percentage": round((kajal_used / kajal_limit) * 100, 2),
                "warning_threshold": 80,
                "limit_exceeded": kajal_used >= kajal_limit,
                "status": "warning" if (kajal_used / kajal_limit) * 100 >= 80 else ("exceeded" if kajal_used >= kajal_limit else "ok"),
                "message": self._get_kajal_status_message((kajal_used / kajal_limit) * 100)
            }
        except Exception as e:
            logger.error(f"Failed to get Kajal data status: {e}", feature="data_limit_ui")
            return {
                "name": "Kajal",
                "used_mb": 0,
                "limit_mb": 512,
                "remaining_mb": 512,
                "percentage": 0,
                "status": "unknown",
                "message": "Data status unknown"
            }

    def _get_status_message(self, percentage: float) -> str:
        """Get status message in Hindi"""
        if percentage >= 100:
            return "Aaj ka data khatam, bada kaam kal karenge"
        elif percentage >= 80:
            return "80% data khatam, ab main halka kaam karunga"
        elif percentage >= 50:
            return "Data theek hai, lekin dhyan rakhein"
        else:
            return "Data sufficient hai"

    def _get_kajal_status_message(self, percentage: float) -> str:
        """Get Kajal status message in Hindi"""
        if percentage >= 100:
            return "Kajal ka data khatam, bade download rok diye"
        elif percentage >= 80:
            return "Kajal ka data 80% khatam, ab main halka kaam karungi"
        else:
            return "Kajal data sufficient hai"

    def set_daily_limit(self, limit_mb: int, service: str = "jarvis") -> bool:
        """Set daily data limit"""
        try:
            if service == "jarvis":
                return data_limit_manager.set_daily_limit(limit_mb)
            elif service == "kajal":
                return settings.set('kajal_daily_limit_mb', limit_mb)
            return False
        except Exception as e:
            logger.error(f"Failed to set daily limit: {e}", feature="data_limit_ui")
            return False

    def toggle_data_saver(self, service: str = "jarvis") -> bool:
        """Toggle data saver mode"""
        try:
            if service == "jarvis":
                current = settings.get('data_saver_mode', False)
                return settings.set('data_saver_mode', not current)
            elif service == "kajal":
                current = settings.get('kajal_data_saver_mode', False)
                return settings.set('kajal_data_saver_mode', not current)
            return False
        except Exception as e:
            logger.error(f"Failed to toggle data saver: {e}", feature="data_limit_ui")
            return False

    def check_auto_reset(self) -> bool:
        """Check if daily reset is needed (at 00:00)"""
        try:
            today = date.today().isoformat()
            if self.last_reset_date != today:
                data_limit_manager.reset_daily_usage()
                self.last_reset_date = today
                settings.set('last_data_reset_date', today)
                logger.info("Daily data usage reset at 00:00", feature="data_limit_ui")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to check auto reset: {e}", feature="data_limit_ui")
            return False

    def should_warn(self) -> bool:
        """Check if warning threshold reached"""
        return data_limit_manager.should_warn()

    def should_pause(self) -> bool:
        """Check if limit exceeded"""
        return data_limit_manager.should_pause()

    def ask_before_large_download(self, size_mb: float) -> Dict[str, Any]:
        """Ask user before large download if data is low"""
        try:
            limit_status = data_limit_manager.get_limit_status()
            remaining = limit_status['remaining_mb']

            if remaining < size_mb:
                return {
                    "ask_user": True,
                    "message": f"Ye kaam {size_mb}MB lega, aapke paas {remaining}MB bacha hai, karun ya kal karun?",
                    "required_mb": size_mb,
                    "available_mb": remaining
                }

            return {
                "ask_user": False,
                "message": "Data sufficient hai",
                "required_mb": size_mb,
                "available_mb": remaining
            }
        except Exception as e:
            logger.error(f"Failed to check download: {e}", feature="data_limit_ui")
            return {
                "ask_user": True,
                "message": "Data check mein error aaya",
                "required_mb": size_mb,
                "available_mb": 0
            }

    def get_feature_usage(self) -> Dict[str, float]:
        """Get data usage by feature"""
        return data_limit_manager.get_all_features_usage()

    def get_ui_meter_data(self) -> Dict[str, Any]:
        """Get data for UI meter display"""
        jarvis_status = self.get_jarvis_data_status()
        kajal_status = self.get_kajal_data_status()

        return {
            "jarvis": jarvis_status,
            "kajal": kajal_status,
            "combined_percentage": round((jarvis_status['percentage'] + kajal_status['percentage']) / 2, 2),
            "data_saver_on": settings.get('data_saver_mode', False),
            "auto_reset": self.auto_reset_enabled,
            "last_reset": self.last_reset_date
        }

    def get_settings_layout(self) -> Dict[str, Any]:
        """Get settings layout for data limit"""
        return {
            "jarvis_limit": {
                "label": "Jarvis Data Limit (MB)",
                "default": 1024,
                "min": 100,
                "max": 5000
            },
            "kajal_limit": {
                "label": "Kajal Data Limit (MB)",
                "default": 512,
                "min": 50,
                "max": 2000
            },
            "data_saver": {
                "label": "Data Saver Mode",
                "default": False
            },
            "auto_reset": {
                "label": "Auto Daily Reset at 00:00",
                "default": True
            },
            "warning_threshold": {
                "label": "Warning Threshold (%)",
                "default": 80
            }
        }


# Global data limit UI instance
data_limit_ui = DataLimitUI()