"""
Background Service Module - Part 5
Handles minimize-to-background, swipe-up to stop, and battery optimization.
Critical rule: Swipe up = stop (not minimize). Auto-restart = OFF.
Target: 5GB RAM phone - service must be very lightweight.
"""

import json
import os
import time
from datetime import datetime
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class BackgroundService:
    """Manages Jarvis background service state"""

    def __init__(self):
        self.service_name = "JarvisBackgroundService"
        self.is_running = False
        self.is_minimized = False
        self.battery_optimization = True  # Default ON
        self.service_start_time = None
        self.minimise_button_enabled = True

    def start_service(self):
        """Start the background service"""
        try:
            self.is_running = True
            self.is_minimized = False
            self.service_start_time = datetime.now().isoformat()

            # Create data directory
            file_manager.ensure_data_dir()

            # Initialize service status
            status = {
                "service": self.service_name,
                "is_running": True,
                "is_minimized": False,
                "start_time": self.service_start_time,
                "battery_optimization": self.battery_optimization,
                "last_update": datetime.now().isoformat()
            }

            file_manager.save_json_file("data/service_status.json", status)
            logger_info(f"{self.service_name} started", "background_service")

            # Start foreground service notification (Android)
            # In real Android: startForegroundService(intent)
            self._show_running_notification()

            return True
        except Exception as e:
            logger_error(f"Failed to start background service: {e}", "background_service")
            return False

    def stop_service(self):
        """Stop the background service completely"""
        try:
            self.is_running = False
            self.is_minimized = False

            # Clear foreground notification
            self._clear_notification()

            # Save stopped status
            status = {
                "service": self.service_name,
                "is_running": False,
                "is_minimized": False,
                "stop_time": datetime.now().isoformat(),
                "battery_optimization": self.battery_optimization
            }
            file_manager.save_json_file("data/service_status.json", status)

            logger_info(f"{self.service_name} stopped", "background_service")
            return True
        except Exception as e:
            logger_error(f"Failed to stop background service: {e}", "background_service")
            return False

    def minimize(self):
        """Minimize Jarvis - move to background (service keeps running)"""
        try:
            if not self.is_running:
                return False

            self.is_minimized = True

            # Show minimized notification
            self._show_minimized_notification()

            logger_info("Jarvis minimized to background", "background_service")
            return True
        except Exception as e:
            logger_error(f"Failed to minimize: {e}", "background_service")
            return False

    def swipe_up_to_band(self):
        """Swipe up - completely stop the service (NOT auto-restart)"""
        try:
            if not self.is_running:
                return False

            self.is_running = False
            self.is_minimized = False

            # Hide all notifications
            self._clear_notification()

            # Save stopped status
            status = {
                "service": self.service_name,
                "is_running": False,
                "is_minimized": False,
                "band_via_swipe": True,
                "stop_time": datetime.now().isoformat()
            }
            file_manager.save_json_file("data/service_status.json", status)

            logger_info("Jarvis stopped via swipe up", "background_service")
            return True
        except Exception as e:
            logger_error(f"Failed to swipe up band: {e}", "background_service")
            return False

    def toggle_battery_optimization(self):
        """Toggle battery optimization setting"""
        try:
            self.battery_optimization = not self.battery_optimization

            status = "ON" if self.battery_optimization else "OFF"
            logger_info(f"Battery optimization {status}", "background_service")

            # Save status
            if self.is_running:
                status_data = file_manager.load_json_file("data/service_status.json")
                status_data["battery_optimization"] = self.battery_optimization
                file_manager.save_json_file("data/service_status.json", status_data)

            # Show user hint if enabling battery optimization
            if not self.battery_optimization:
                logger_info(
                    "Jarvis ko background me chalane ke liye Battery Optimization OFF karo",
                    "background_service"
                )

            return self.battery_optimization
        except Exception as e:
            logger_error(f"Failed to toggle battery optimization: {e}", "background_service")
            return self.battery_optimization

    def _show_running_notification(self):
        """Show notification when service is running"""
        try:
            # Android notification: "Jarvis background me chal raha hai - Minimise hai, par kaam kar raha hai"
            # with "Jarvis Kholu" and "STOP / BAND KARO" buttons
            notification = {
                "title": "Jarvis",
                "text": "background me chal raha hai - Minimise hai, par kaam kar raha hai",
                "action_buttons": [
                    {"label": "Jarvis Kholu", "action": "minimize_off"},
                    {"label": "STOP / BAND KARO", "action": "stop"}
                ]
            }
            file_manager.save_json_file("data/notification_status.json", notification)
        except Exception as e:
            logger_error(f"Failed to show running notification: {e}", "background_service")

    def _show_minimized_notification(self):
        """Show notification when service is minimized"""
        try:
            notification = {
                "title": "Jarvis",
                "text": "Minimise mode - Background me kaam chal raha hai",
                "action_buttons": [
                    {"label": "Jarvis Kholu", "action": "restore"},
                    {"label": "STOP / BAND KARO", "action": "stop"}
                ]
            }
            file_manager.save_json_file("data/notification_status.json", notification)
        except Exception as e:
            logger_error(f"Failed to show minimized notification: {e}", "background_service")

    def _clear_notification(self):
        """Clear all Jarvis notifications"""
        try:
            file_manager.save_json_file("data/notification_status.json", {})
        except Exception as e:
            logger_error(f"Failed to clear notification: {e}", "background_service")

    def get_service_status(self):
        """Get current service status"""
        try:
            status = file_manager.load_json_file("data/service_status.json")
            return {
                "is_running": status.get("is_running", False),
                "is_minimized": status.get("is_minimized", False),
                "battery_optimization": status.get("battery_optimization", True),
                "service_uptime": status.get("start_time", "")
            }
        except Exception as e:
            logger_error(f"Failed to get service status: {e}", "background_service")
            return {
                "is_running": False,
                "is_minimized": False,
                "battery_optimization": True
            }


# Global background service instance
background_service = BackgroundService()