"""
Data Limit Manager Module
Handles internet data usage tracking and limits
"""

import json
import os
from datetime import datetime, date
from typing import Dict, Any, Optional
from config.settings import settings


class DataLimitManager:
    """Manages internet data usage and limits"""

    def __init__(self):
        self.usage_file = "data/data_usage.json"
        self.usage_data = self.load_usage_data()

    def load_usage_data(self) -> Dict[str, Any]:
        """Load data usage history from file"""
        try:
            if os.path.exists(self.usage_file):
                with open(self.usage_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading usage data: {e}")
        return {
            "daily_usage": {},
            "total_usage_mb": 0,
            "features_usage": {}
        }

    def save_usage_data(self) -> bool:
        """Save usage data to file"""
        try:
            os.makedirs(os.path.dirname(self.usage_file), exist_ok=True)
            with open(self.usage_file, 'w', encoding='utf-8') as f:
                json.dump(self.usage_data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving usage data: {e}")
            return False

    def get_current_date(self) -> str:
        """Get current date in YYYY-MM-DD format"""
        return date.today().isoformat()

    def check_and_reset_daily(self) -> bool:
        """Check if daily reset is needed"""
        today = self.get_current_date()
        if today not in self.usage_data['daily_usage']:
            self.usage_data['daily_usage'][today] = {
                "usage_mb": 0,
                "features": {}
            }
            return True
        return False

    def reset_daily_usage(self) -> bool:
        """Reset daily usage to zero"""
        try:
            today = self.get_current_date()
            self.usage_data['daily_usage'][today] = {
                "usage_mb": 0,
                "features": {}
            }
            return self.save_usage_data()
        except Exception as e:
            print(f"Error resetting daily usage: {e}")
            return False

    def track_usage(self, feature: str, amount_mb: float, service: str = "jarvis") -> bool:
        """Track data usage for a specific feature and service"""
        try:
            today = self.get_current_date()

            # Initialize daily data if needed
            if today not in self.usage_data['daily_usage']:
                self.usage_data['daily_usage'][today] = {
                    "usage_mb": 0,
                    "kajal_usage_mb": 0,
                    "features": {}
                }

            # Initialize feature usage if needed
            if feature not in self.usage_data['daily_usage'][today]['features']:
                self.usage_data['daily_usage'][today]['features'][feature] = 0

            # Update usage based on service
            if service == "kajal":
                self.usage_data['daily_usage'][today]['kajal_usage_mb'] += amount_mb
            else:
                self.usage_data['daily_usage'][today]['usage_mb'] += amount_mb

            self.usage_data['daily_usage'][today]['features'][feature] += amount_mb

            # Update total usage
            self.usage_data['total_usage_mb'] += amount_mb

            return self.save_usage_data()
        except Exception as e:
            print(f"Error tracking usage: {e}")
            return False

    def get_daily_usage(self, date_str: Optional[str] = None) -> Dict[str, Any]:
        """Get usage for a specific date or today"""
        target_date = date_str if date_str else self.get_current_date()

        if target_date in self.usage_data['daily_usage']:
            return self.usage_data['daily_usage'][target_date]
        return {"usage_mb": 0, "features": {}}

    def get_all_time_usage(self) -> float:
        """Get total usage across all dates"""
        return self.usage_data.get('total_usage_mb', 0)

    def get_limit_status(self) -> Dict[str, Any]:
        """Get current limit status for Jarvis"""
        daily_usage = self.get_daily_usage()
        limit_mb = settings.get('daily_data_limit_mb', 1024)
        used_mb = daily_usage.get('usage_mb', 0)
        remaining_mb = limit_mb - used_mb
        percentage = round((used_mb / limit_mb) * 100, 2)

        # Check if limit exceeded
        limit_exceeded = used_mb >= limit_mb

        return {
            "used_mb": used_mb,
            "limit_mb": limit_mb,
            "remaining_mb": max(0, remaining_mb),
            "percentage": percentage,
            "limit_exceeded": limit_exceeded,
            "warning_threshold": 80
        }

    def get_kajal_limit_status(self) -> Dict[str, Any]:
        """Get current limit status for Kajal (separate meter)"""
        daily_usage = self.get_daily_usage()
        kajal_usage = daily_usage.get('kajal_usage_mb', 0)
        limit_mb = settings.get('kajal_daily_limit_mb', 512)
        remaining_mb = limit_mb - kajal_usage
        percentage = round((kajal_usage / limit_mb) * 100, 2)
        limit_exceeded = kajal_usage >= limit_mb

        return {
            "used_mb": kajal_usage,
            "limit_mb": limit_mb,
            "remaining_mb": max(0, remaining_mb),
            "percentage": percentage,
            "limit_exceeded": limit_exceeded,
            "warning_threshold": 80
        }

    def track_usage(self, feature: str, amount_mb: float, service: str = "jarvis") -> bool:
        """Track data usage for a specific feature and service"""
        try:
            today = self.get_current_date()

            # Initialize daily data if needed
            if today not in self.usage_data['daily_usage']:
                self.usage_data['daily_usage'][today] = {
                    "usage_mb": 0,
                    "kajal_usage_mb": 0,
                    "features": {}
                }

            # Initialize feature usage if needed
            if feature not in self.usage_data['daily_usage'][today]['features']:
                self.usage_data['daily_usage'][today]['features'][feature] = 0

            # Update usage based on service
            if service == "kajal":
                self.usage_data['daily_usage'][today]['kajal_usage_mb'] += amount_mb
            else:
                self.usage_data['daily_usage'][today]['usage_mb'] += amount_mb

            self.usage_data['daily_usage'][today]['features'][feature] += amount_mb

            # Update total usage
            self.usage_data['total_usage_mb'] += amount_mb

            return self.save_usage_data()
        except Exception as e:
            print(f"Error tracking usage: {e}")
            return False

    def should_warn(self) -> bool:
        """Check if warning threshold is reached (80%)"""
        status = self.get_limit_status()
        return status['percentage'] >= 80 and not status['limit_exceeded']

    def should_pause(self) -> bool:
        """Check if limit is exceeded (100%)"""
        status = self.get_limit_status()
        return status['limit_exceeded']

    def get_feature_usage(self, feature: str) -> Dict[str, Any]:
        """Get usage for a specific feature"""
        today = self.get_current_date()
        daily_usage = self.get_daily_usage(today)

        if feature in daily_usage.get('features', {}):
            return {
                "feature": feature,
                "usage_mb": daily_usage['features'][feature],
                "total_usage": daily_usage['usage_mb']
            }

        return {
            "feature": feature,
            "usage_mb": 0,
            "total_usage": daily_usage['usage_mb']
        }

    def get_all_features_usage(self) -> Dict[str, float]:
        """Get usage for all tracked features"""
        today = self.get_current_date()
        daily_usage = self.get_daily_usage(today)

        return daily_usage.get('features', {})

    def clear_usage_history(self, days_to_keep: int = 7) -> bool:
        """Clear usage history, keeping only recent days"""
        try:
            current_date = date.today()
            cutoff_date = (current_date - date.timedelta(days=days_to_keep)).isoformat()

            # Remove old daily records
            self.usage_data['daily_usage'] = {
                date_str: data for date_str, data in self.usage_data['daily_usage'].items()
                if date_str >= cutoff_date
            }

            # Recalculate total usage
            total = 0
            for data in self.usage_data['daily_usage'].values():
                total += data.get('usage_mb', 0)
            self.usage_data['total_usage_mb'] = total

            return self.save_usage_data()
        except Exception as e:
            print(f"Error clearing usage history: {e}")
            return False

    def set_daily_limit(self, limit_mb: int) -> bool:
        """Set daily data limit"""
        try:
            return settings.set('daily_data_limit_mb', limit_mb)
        except Exception as e:
            print(f"Error setting daily limit: {e}")
            return False


# Global data limit manager instance
data_limit_manager = DataLimitManager()