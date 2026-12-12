"""
Background Service Module
Handles foreground service and background operations
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from utils.logger import logger


class BackgroundService:
    """Manages Jarvis background service"""

    def __init__(self):
        self.service_file = "data/service_status.json"
        self.status = "stopped"

    def load_status(self) -> str:
        """Load service status from file"""
        try:
            if os.path.exists(self.service_file):
                with open(self.service_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('status', 'stopped')
        except Exception as e:
            logger.error(f"Failed to load service status: {e}", feature="background_service")
        return "stopped"

    def save_status(self, status: str) -> bool:
        """Save service status to file"""
        try:
            with open(self.service_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'status': status,
                    'last_updated': datetime.now().isoformat()
                }, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save service status: {e}", feature="background_service")
            return False

    def start(self) -> bool:
        """Foreground service shuru karo (Part 5.1: minimise par chalu).
        Pehle status file 'running' likho, phir Android service jagao —
        service ka loop isi file ko dekh kar chalta hai."""
        try:
            self.status = "running"
            saved = self.save_status(self.status)
            if saved:
                try:
                    from core.android_bridge import IS_ANDROID, start_bg_service
                    if IS_ANDROID and not start_bg_service():
                        logger.error("Android bg service start nahi hua", feature="background_service")
                except Exception as e:
                    logger.error(f"BG service bridge fail: {e}", feature="background_service")
            return saved
        except Exception as e:
            logger.error(f"Failed to start service: {e}", feature="background_service")
            return False

    def stop(self) -> bool:
        """Service band karo (Part 5.2/5.3: STOP dabaye ya Recent se swipe —
        status file 'stopped' hote hi service loop 2 second me ruk jata hai,
        dobara auto-start NAHI hota, sticky nahi hai)."""
        try:
            self.status = "stopped"
            saved = self.save_status(self.status)
            try:
                from core.android_bridge import IS_ANDROID, stop_bg_service
                if IS_ANDROID:
                    stop_bg_service()
            except Exception as e:
                logger.error(f"BG service stop bridge fail: {e}", feature="background_service")
            return saved
        except Exception as e:
            logger.error(f"Failed to stop service: {e}", feature="background_service")
            return False

    def is_running(self) -> bool:
        """Check if service is running"""
        return self.status == "running"

    def get_status_info(self) -> Dict[str, Any]:
        """Get detailed status information"""
        try:
            return {
                "status": self.status,
                "last_updated": datetime.now().isoformat(),
                "running": self.is_running(),
                "description": {
                    "running": "Background me chal raha hai - Minimise hai, par kaam kar raha hai",
                    "stopped": "Band hai - Background me koi kaam nahi kar raha"
                }.get(self.status, "Unknown")
            }
        except Exception as e:
            logger.error(f"Failed to get status info: {e}", feature="background_service")
            return {
                "status": "unknown",
                "running": False,
                "description": "Status unknown"
            }

    def get_notification(self) -> str:
        """Get notification text for status bar"""
        if self.is_running():
            return "Jarvis background me chal raha hai - Minimise hai, par kaam kar raha hai"
        else:
            return "Jarvis Band hai"

    def get_stop_button_text(self) -> str:
        """Get stop button text"""
        if self.is_running():
            return "STOP / BAND KARO"
        else:
            return "START / CHALU KARO"

    def get_minimize_button_text(self) -> str:
        """Get minimize button text"""
        if self.is_running():
            return "MINIMIZE"
        else:
            return "START"


# Global background service instance
background_service = BackgroundService()