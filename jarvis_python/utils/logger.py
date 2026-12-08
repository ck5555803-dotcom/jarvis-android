"""
Logging System Module
Handles debug logging, error catching, and Hindi error messages
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List
from config.settings import settings


class Logger:
    """Central logging system for Jarvis"""

    def __init__(self):
        self.log_file = "data/debug_log.json"
        self.max_logs = 1000  # Keep only last 1000 logs
        self.error_codes = {
            "CRASH": "App crashed unexpectedly",
            "PERMISSION_DENIED": "Permission required but not granted",
            "AUDIO_ERROR": "Audio input/output error",
            "NETWORK_ERROR": "Internet connection failed",
            "FILE_ERROR": "File operation failed",
            "MODEL_ERROR": "AI model loading error",
            "UI_ERROR": "UI rendering error",
            "MEMORY_ERROR": "Memory allocation error",
            "DATA_ERROR": "Data storage error",
            "SYSTEM_ERROR": "General system error"
        }

    def log(self, message: str, level: str = "INFO", feature: str = "general", reason: str = "") -> bool:
        """Log a message with timestamp and level"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "level": level,
                "feature": feature,
                "message": message,
                "reason": reason,
                "user_action": "manual"
            }

            # Load existing logs
            logs = self._load_logs()

            # Add new log
            logs.append(log_entry)

            # Trim if exceeds max
            if len(logs) > self.max_logs:
                logs = logs[-self.max_logs:]

            # Save logs
            return self._save_logs(logs)
        except Exception as e:
            print(f"Error logging: {e}")
            return False

    def error(self, message: str, feature: str = "general", reason: str = "") -> bool:
        """Log an error message"""
        return self.log(message, level="ERROR", feature=feature, reason=reason)

    def warning(self, message: str, feature: str = "general") -> bool:
        """Log a warning message"""
        return self.log(message, level="WARNING", feature=feature)

    def info(self, message: str, feature: str = "general") -> bool:
        """Log an info message"""
        return self.log(message, level="INFO", feature=feature)

    def _load_logs(self) -> List[Dict[str, Any]]:
        """Load logs from file"""
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading logs: {e}")
        return []

    def _save_logs(self, logs: List[Dict[str, Any]]) -> bool:
        """Save logs to file"""
        try:
            os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving logs: {e}")
            return False

    def get_logs(self, feature: str = None, level: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get logs with optional filters"""
        try:
            logs = self._load_logs()

            # Apply filters
            if feature:
                logs = [log for log in logs if log['feature'] == feature]

            if level:
                logs = [log for log in logs if log['level'] == level]

            # Return in reverse chronological order
            return logs[-limit:] if limit else logs

        except Exception as e:
            print(f"Error getting logs: {e}")
            return []

    def get_errors(self, feature: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all error logs"""
        return self.get_logs(feature=feature, level="ERROR", limit=limit)

    def get_error_summary(self, feature: str = None) -> Dict[str, Any]:
        """Get error summary for a feature"""
        errors = self.get_errors(feature=feature)

        error_counts = {}
        for error in errors:
            feature_name = error['feature']
            if feature_name not in error_counts:
                error_counts[feature_name] = 0
            error_counts[feature_name] += 1

        return {
            "total_errors": len(errors),
            "errors_by_feature": error_counts,
            "recent_errors": errors[:10] if len(errors) > 10 else errors
        }

    def clear_logs(self) -> bool:
        """Clear all logs"""
        try:
            return self._save_logs([])
        except Exception as e:
            print(f"Error clearing logs: {e}")
            return False

    def get_hindi_error_message(self, error_code: str, feature: str = "") -> str:
        """Get Hindi explanation for an error"""
        error_descriptions = {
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

        if error_code in error_descriptions:
            return error_descriptions[error_code]

        if feature:
            return f"Sir, {feature} me problem aayi hai. Main fix karne ki koshish kar raha hun."

        return "Sir, koi problem aayi hai. Main check kar raha hun."

    def create_error_screen(self, error: str, feature: str = "general") -> str:
        """Create user-friendly error screen message"""
        return f"""
        ❌ Error Aaya Hai

        Sir, maine dekha ki {feature} me problem aayi hai.

        {self.get_hindi_error_message("CRASH", feature)}

        Error Code: {error}
        Time: {datetime.now().strftime('%H:%M:%S')}

        Main apne andar se fix karne ki koshish kar raha hun.
        Aap Screen ka screenshot le kar mujhe bhej sakte ho.
        """

    def log_exception(self, exception: Exception, feature: str = "general") -> bool:
        """Log an exception with traceback"""
        try:
            import traceback
            tb = traceback.format_exc()

            error_message = f"Exception: {str(exception)}\n\nTraceback:\n{tb}"

            return self.error(
                message=str(exception),
                feature=feature,
                reason=tb
            )
        except Exception:
            return False


# Global logger instance
logger = Logger()