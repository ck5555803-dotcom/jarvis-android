"""
Debug Page Module
Debugging and error logging page
Log likhne ke methods: ui/debug_logging.py (DebugLoggingMixin)
"""

import os
from datetime import datetime
from typing import Dict, Any, List
from utils.logger import logger
from utils.file_manager import file_manager
from ui.debug_logging import DebugLoggingMixin


class DebugPage(DebugLoggingMixin):
    """Debug page for viewing logs, errors, and crash reports"""

    def __init__(self):
        self.log_file = "data/debug_log.json"
        self.crash_file = "data/crash_reports.json"
        self.crash_reports = []

    def load_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Load debug logs"""
        try:
            logs = file_manager.load_json_file(self.log_file)
            if not isinstance(logs, list):
                logs = []
            return logs[-limit:] if len(logs) > limit else logs
        except Exception as e:
            logger.error(f"Failed to load logs: {e}", feature="ui_debug_page")
            return []

    def load_crash_reports(self) -> List[Dict[str, Any]]:
        """Load crash reports"""
        try:
            data = file_manager.load_json_file(self.crash_file)
            self.crash_reports = data if isinstance(data, list) else []
            return self.crash_reports
        except Exception as e:
            logger.error(f"Failed to load crash reports: {e}", feature="ui_debug_page")
            return []

    def get_recent_errors(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent errors"""
        try:
            logs = self.load_logs()
            errors = [log for log in logs if log.get('level') == 'ERROR']
            return errors[-limit:] if len(errors) > limit else errors
        except Exception as e:
            logger.error(f"Failed to get recent errors: {e}", feature="ui_debug_page")
            return []

    def get_error_summary(self) -> Dict[str, Any]:
        """Get error summary"""
        try:
            logs = self.load_logs()
            error_count = sum(1 for log in logs if log.get('level') == 'ERROR')

            feature_errors = {}
            for log in logs:
                if log.get('level') == 'ERROR':
                    feature = log.get('feature', 'unknown')
                    if feature not in feature_errors:
                        feature_errors[feature] = 0
                    feature_errors[feature] += 1

            return {
                "total_errors": error_count,
                "errors_by_feature": feature_errors,
                "recent_errors": logs[-10:] if len(logs) > 10 else logs
            }
        except Exception as e:
            logger.error(f"Failed to get error summary: {e}", feature="ui_debug_page")
            return {
                "total_errors": 0,
                "errors_by_feature": {},
                "recent_errors": []
            }

    def get_hindi_error_description(self, error_level: str, feature: str = "") -> str:
        """Get Hindi description for error"""
        descriptions = {
            "CRASH": "App crash ho gayi. Main apne andar se fix karne ki koshish kar raha hun.",
            "PERMISSION_DENIED": "Jarvis ko permission chahiye. Aap permission de dein.",
            "AUDIO_ERROR": "Awaaz kaam nahi kar rahi. Check karein ki microphone ON hai ya nahi.",
            "NETWORK_ERROR": "Internet nahi mil raha. Check connection aur try karne do.",
            "FILE_ERROR": "File kaam nahi kar rahi. Check storage permission.",
            "MODEL_ERROR": "AI model load nahi ho rahi. Restart jarvis try karein.",
            "UI_ERROR": "UI display me problem hai. Screen refresh karein.",
            "MEMORY_ERROR": "Memory full ho gayi. Close koi bhi background app.",
            "DATA_ERROR": "Data save nahi ho raha. Storage permission check karein.",
            "SYSTEM_ERROR": "System me problem hai. Restart jarvis try karein."
        }

        if error_level in descriptions:
            return descriptions[error_level]

        if feature:
            return f"Sir, {feature} me problem aayi hai. Main fix karne ki koshish kar raha hun."

        return "Sir, koi problem aayi hai. Main check kar raha hun."

    def create_error_screen(self, error: str, feature: str = "general") -> str:
        """Create user-friendly error screen message"""
        return f"""
        ❌ Error Aaya Hai

        Sir, maine dekha ki {feature} me problem aayi hai.

        {self.get_hindi_error_description("CRASH", feature)}

        Error Code: {error}
        Time: {datetime.now().strftime('%H:%M:%S')}

        Main apne andar se fix karne ki koshish kar raha hun.
        Aap Screen ka screenshot le kar mujhe bhej sakte ho.
        """

    def get_crash_summary(self) -> Dict[str, Any]:
        """Get crash summary"""
        try:
            crashes = self.load_crash_reports()

            status_counts = {
                "pending": 0,
                "resolved": 0,
                "skipped": 0
            }

            for crash in crashes:
                status = crash.get('status', 'pending')
                if status in status_counts:
                    status_counts[status] += 1

            return {
                "total_crashes": len(crashes),
                "status_counts": status_counts,
                "recent_crashes": crashes[-10:] if len(crashes) > 10 else crashes
            }
        except Exception as e:
            logger.error(f"Failed to get crash summary: {e}", feature="ui_debug_page")
            return {
                "total_crashes": 0,
                "status_counts": {"pending": 0, "resolved": 0, "skipped": 0},
                "recent_crashes": []
            }

    def clear_logs(self) -> bool:
        """Clear all logs"""
        try:
            return file_manager.save_json_file(self.log_file, [])
        except Exception as e:
            logger.error(f"Failed to clear logs: {e}", feature="ui_debug_page")
            return False

    def clear_crash_reports(self) -> bool:
        """Clear all crash reports"""
        try:
            self.crash_reports = []
            return file_manager.save_json_file(self.crash_file, [])
        except Exception as e:
            logger.error(f"Failed to clear crash reports: {e}", feature="ui_debug_page")
            return False

    def get_debug_info(self) -> Dict[str, Any]:
        """Get debug information"""
        try:
            return {
                "log_file_size": os.path.getsize(self.log_file) if os.path.exists(self.log_file) else 0,
                "crash_file_size": os.path.getsize(self.crash_file) if os.path.exists(self.crash_file) else 0,
                "data_directory_size": self._get_data_directory_size(),
                "total_logs": len(self.load_logs()),
                "total_crashes": len(self.load_crash_reports()),
                "logs_file_path": self.log_file,
                "crash_file_path": self.crash_file
            }
        except Exception as e:
            logger.error(f"Failed to get debug info: {e}", feature="ui_debug_page")
            return {
                "log_file_size": 0,
                "crash_file_size": 0,
                "data_directory_size": 0,
                "total_logs": 0,
                "total_crashes": 0,
                "logs_file_path": self.log_file,
                "crash_file_path": self.crash_file
            }

    def _get_data_directory_size(self) -> int:
        """Get total size of data directory"""
        try:
            total_size = 0
            for dirpath, dirnames, filenames in os.walk("data"):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if os.path.exists(filepath):
                        total_size += os.path.getsize(filepath)
            return total_size
        except Exception as e:
            logger.error(f"Failed to get data directory size: {e}", feature="ui_debug_page")
            return 0

    def get_debug_ui_layout(self) -> Dict[str, Any]:
        """Get debug page UI layout"""
        return {
            "tabs": {
                "logs": {
                    "title": "Logs",
                    "enabled": True
                },
                "errors": {
                    "title": "Errors",
                    "enabled": True
                },
                "crashes": {
                    "title": "Crashes",
                    "enabled": True
                },
                "summary": {
                    "title": "Summary",
                    "enabled": True
                }
            },
            "actions": {
                "clear_logs": True,
                "clear_crashes": True,
                "export_logs": True,
                "export_crashes": True
            }
        }


# Global debug page instance
debug_page = DebugPage()
