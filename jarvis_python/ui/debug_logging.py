"""
Debug Logging Mixin
Log/crash likhne ke methods (debug_page.py se split).
"""

from datetime import datetime
from utils.logger import logger
from utils.file_manager import file_manager


class DebugLoggingMixin:
    """Log likhne ke methods DebugPage ke liye (self.log_file/crash_file/crash_reports/load_* expect karta hai)."""

    def log_error(self, message: str, feature: str = "general", reason: str = "") -> bool:
        """Log an error"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "level": "ERROR",
                "feature": feature,
                "message": message,
                "reason": reason,
                "user_action": "manual"
            }
            logs = self.load_logs()
            logs.append(log_entry)
            if len(logs) > 1000:
                logs = logs[-1000:]
            return file_manager.save_json_file(self.log_file, logs)
        except Exception as e:
            logger.error(f"Failed to log error: {e}", feature="ui_debug_page")
            return False

    def log_warning(self, message: str, feature: str = "general") -> bool:
        """Log a warning"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "level": "WARNING",
                "feature": feature,
                "message": message,
                "reason": "",
                "user_action": "manual"
            }
            logs = self.load_logs()
            logs.append(log_entry)
            if len(logs) > 1000:
                logs = logs[-1000:]
            return file_manager.save_json_file(self.log_file, logs)
        except Exception as e:
            logger.error(f"Failed to log warning: {e}", feature="ui_debug_page")
            return False

    def log_info(self, message: str, feature: str = "general") -> bool:
        """Log an info message"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "level": "INFO",
                "feature": feature,
                "message": message,
                "reason": "",
                "user_action": "manual"
            }
            logs = self.load_logs()
            logs.append(log_entry)
            if len(logs) > 1000:
                logs = logs[-1000:]
            return file_manager.save_json_file(self.log_file, logs)
        except Exception as e:
            logger.error(f"Failed to log info: {e}", feature="ui_debug_page")
            return False

    def record_crash(self, error: str, traceback: str = "", feature: str = "general") -> bool:
        """Record a crash"""
        try:
            crash_report = {
                "timestamp": datetime.now().isoformat(),
                "error": error,
                "traceback": traceback,
                "feature": feature,
                "status": "pending",
                "attempts": 1
            }
            self.crash_reports.append(crash_report)
            if len(self.crash_reports) > 50:
                self.crash_reports = self.crash_reports[-50:]
            return file_manager.save_json_file(self.crash_file, self.crash_reports)
        except Exception as e:
            logger.error(f"Failed to record crash: {e}", feature="ui_debug_page")
            return False
