"""
Internet Data Limit Manager - Part 4
Tracks daily data usage, enforces limits, and provides smart controls.
Target: 5GB RAM phone - keep tracking light and efficient.
"""

import json
import os
from datetime import datetime, date
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class DataLimitManager:
    """Manages daily data usage limits and smart controls"""

    def __init__(self, default_limit_mb=1024):
        self.default_limit_mb = default_limit_mb  # Default 1GB
        self.data_usage_file = "data/data_usage.json"
        self.settings_file = "data/settings.json"
        self.data_saver_enabled = False

    def load_settings(self):
        """Load or initialize data limit settings"""
        try:
            settings = file_manager.load_json_file(self.settings_file)
            if "data_limit_mb" not in settings:
                settings["data_limit_mb"] = self.default_limit_mb
                settings["data_saver_enabled"] = False
                file_manager.save_json_file(self.settings_file, settings)
            return settings
        except Exception as e:
            logger_error(f"Failed to load data settings: {e}", "data_limit")
            # Initialize default settings
            file_manager.save_json_file(self.settings_file, {
                "data_limit_mb": self.default_limit_mb,
                "data_saver_enabled": False
            })
            return {"data_limit_mb": self.default_limit_mb, "data_saver_enabled": False}

    def check_and_reset_daily(self):
        """Check today's data usage and reset if new day"""
        try:
            settings = self.load_settings()
            limit_mb = settings.get("data_limit_mb", self.default_limit_mb)
            data_saver = settings.get("data_saver_enabled", False)

            # Get today's date
            today = date.today().isoformat()
            usage_data = file_manager.load_json_file(self.data_usage_file)

            # Check if we need to reset (new day)
            if usage_data.get("date") != today:
                # Save previous day's data before resetting
                if usage_data.get("used_mb", 0) > 0:
                    logger_info(f"Daily reset: {usage_data['used_mb']}MB used on previous day", "data_limit")
                
                # Reset usage for new day
                usage_data = {
                    "date": today,
                    "used_mb": 0,
                    "daily_limit_mb": limit_mb,
                    "data_saver_enabled": data_saver,
                    "apps_usage": {}
                }
                file_manager.save_json_file(self.data_usage_file, usage_data)

            return self._get_limit_status(usage_data, limit_mb, data_saver)

        except Exception as e:
            logger_error(f"Failed to check and reset daily: {e}", "data_limit")
            return {"limit_exceeded": False, "used_mb": 0, "remaining_mb": self.default_limit_mb, "percent_used": 0}

    def track_usage(self, app_name, mb_used):
        """Track data usage for a specific app/feature"""
        try:
            today = date.today().isoformat()
            usage_data = file_manager.load_json_file(self.data_usage_file)

            # Ensure date is today
            if usage_data.get("date") != today:
                # Reset for new day
                usage_data = {
                    "date": today,
                    "used_mb": 0,
                    "daily_limit_mb": usage_data.get("daily_limit_mb", 1024),
                    "data_saver_enabled": usage_data.get("data_saver_enabled", False),
                    "apps_usage": {}
                }

            # Update total usage
            current_used = usage_data.get("used_mb", 0)
            new_total = current_used + mb_used
            usage_data["used_mb"] = new_total

            # Update app-specific usage
            apps_usage = usage_data.get("apps_usage", {})
            if app_name in apps_usage:
                apps_usage[app_name] = apps_usage.get(app_name, 0) + mb_used
            else:
                apps_usage[app_name] = mb_used
            usage_data["apps_usage"] = apps_usage

            # Save updated usage
            file_manager.save_json_file(self.data_usage_file, usage_data)

            # Check if limit exceeded
            limit_mb = usage_data.get("daily_limit_mb", 1024)
            percent_used = (new_total / limit_mb) * 100 if limit_mb > 0 else 0

            return {
                "used_mb": new_total,
                "remaining_mb": max(0, limit_mb - new_total),
                "percent_used": round(percent_used, 1),
                "limit_exceeded": new_total >= limit_mb
            }

        except Exception as e:
            logger_error(f"Failed to track usage: {e}", "data_limit")
            return {"used_mb": 0, "remaining_mb": 0, "percent_used": 0, "limit_exceeded": False}

    def _get_limit_status(self, usage_data, limit_mb, data_saver):
        """Get current limit status"""
        used_mb = usage_data.get("used_mb", 0)
        remaining_mb = max(0, limit_mb - used_mb)
        percent_used = (used_mb / limit_mb) * 100 if limit_mb > 0 else 0

        limit_exceeded = used_mb >= limit_mb

        # Smart control logic
        if not data_saver:
            # Warning at 80%
            if percent_used >= 80 and percent_used < 100:
                pass  # Will be reported in get_limit_status
            # Blocked at 100%
            if percent_used >= 100:
                pass

        return {
            "limit_exceeded": limit_exceeded,
            "used_mb": used_mb,
            "remaining_mb": remaining_mb,
            "percent_used": round(percent_used, 1),
            "data_saver_enabled": data_saver,
            "daily_limit_mb": limit_mb
        }

    def get_limit_status(self):
        """Public method to get data limit status"""
        try:
            settings = self.load_settings()
            limit_mb = settings.get("data_limit_mb", self.default_limit_mb)
            data_saver = settings.get("data_saver_enabled", False)
            usage_data = file_manager.load_json_file(self.data_usage_file)

            return self._get_limit_status(usage_data, limit_mb, data_saver)
        except Exception as e:
            logger_error(f"Failed to get limit status: {e}", "data_limit")
            return {
                "limit_exceeded": False,
                "used_mb": 0,
                "remaining_mb": limit_mb,
                "percent_used": 0,
                "data_saver_enabled": False
            }

    def set_daily_limit(self, mb):
        """Set daily data limit"""
        try:
            settings = file_manager.load_json_file(self.settings_file)
            settings["data_limit_mb"] = mb
            file_manager.save_json_file(self.settings_file, settings)
            logger_info(f"Daily limit set to {MB}MB", "data_limit")
            return True
        except Exception as e:
            logger_error(f"Failed to set daily limit: {e}", "data_limit")
            return False

    def toggle_data_saver(self):
        """Toggle data saver mode"""
        try:
            settings = file_manager.load_json_file(self.settings_file)
            settings["data_saver_enabled"] = not settings.get("data_saver_enabled", False)
            file_manager.save_json_file(self.settings_file, settings)
            self.data_saver_enabled = settings["data_saver_enabled"]
            status = "ON" if self.data_saver_enabled else "OFF"
            logger_info(f"Data saver mode {status}", "data_limit")
            return self.data_saver_enabled
        except Exception as e:
            logger_error(f"Failed to toggle data saver: {e}", "data_limit")
            return False

    def get_smart_control_advice(self, requested_mb):
        """Get smart control advice based on current usage and limits"""
        try:
            status = self.get_limit_status()
            advised = True
            message = ""

            if status["percent_used"] >= 100:
                advised = False
                message = "Aaj ka data khatam, bada kaam kal karenge"
            elif status["percent_used"] >= 80:
                advised = True
                message = "80% data khatam, ab main halka kaam karunga"
                # But allow small requests
                if requested_mb and requested_mb < 50:
                    advised = True
                    message = f"Chhota kaam ke liye {requested_mb}MB allow hai"
            elif status["percent_used"] >= 50:
                advised = True
                message = f"Data 50% poora Hua, {status['remaining_mb']}MB bacha hai"
            else:
                advised = True
                message = f"Aaj {status['remaining_mb']}MB bacha hai"

            return {
                "allowed": advised,
                "message": message,
                "remaining_mb": status["remaining_mb"],
                "percent_used": status["percent_used"]
            }
        except Exception as e:
            logger_error(f"Failed to get smart control advice: {e}", "data_limit")
            return {"allowed": True, "message": "Check karein", "remaining_mb": 0, "percent_used": 0}