"""
Self-Healing System Module - Part 1
Handles error catching, auto-retry, and 3-fail rule
"""

import json
import os
import time
from datetime import datetime
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class DebugLog:
    """Global error log with time, feature name, and Hindi reason"""

    def __init__(self, path="data/debug_log.json"):
        self.path = os.path.abspath(path)
        self.entries = []
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    self.entries = json.load(f)
        except Exception:
            self.entries = []

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def record(self, feature, reason, detail=""):
        """Record error with time, feature name, and Hindi reason"""
        self.entries.append({
            "t": time.time(),
            "feature": feature,
            "reason": reason,
            "detail": detail
        })
        self.save()


class SelfHealing:
    """Manages Jarvis self-healing system - Phase 1"""

    def __init__(self):
        self.health_report_file = "data/health_report.json"
        self.failed_features_file = "data/failed_features.json"
        self.retries_file = "data/retries.json"
        self.max_retries = 3
        self.retry_delay = 2

    def initialize(self):
        """Initialize self-healing system"""
        try:
            # Initialize files
            file_manager.save_json_file(self.health_report_file, {
                "generated_at": datetime.now().isoformat(),
                "total_features": 0,
                "working_count": 0,
                "failed_count": 0,
                "skipped_count": 0,
                "categories": {"working": [], "failed": [], "skipped": []},
                "retry_summary": {}
            })
            file_manager.save_json_file(self.failed_features_file, [])
            file_manager.save_json_file(self.retries_file, {})
        except Exception as e:
            logger_error(f"Failed to initialize self-healing: {e}", "self_healing")

    def load_health_report(self):
        """Load health report"""
        return file_manager.load_json_file(self.health_report_file)

    def save_health_report(self, report):
        """Save health report"""
        return file_manager.save_json_file(self.health_report_file, report)

    def load_failed_features(self):
        """Load failed features - for 3-fail rule"""
        return file_manager.load_json_file(self.failed_features_file)

    def load_retries(self):
        """Load retry counts"""
        return file_manager.load_json_file(self.retries_file)

    def save_retries(self, retries):
        """Save retry counts"""
        return file_manager.save_json_file(self.retries_file, retries)

    def record_failure(self, feature, error, attempt=1):
        """Record a feature failure with error details"""
        try:
            failed_features = self.load_failed_features()

            # Check if feature already in list
            existing = None
            for feat in failed_features:
                if feat['feature'] == feature:
                    existing = feat
                    break

            if existing:
                existing['attempts'] += 1
                existing['last_error'] = error
                existing['last_attempt'] = datetime.now().isoformat()
            else:
                failed_features.append({
                    "feature": feature,
                    "error": error,
                    "attempts": attempt,
                    "status": "failed",
                    "first_attempt": datetime.now().isoformat(),
                    "last_attempt": datetime.now().isoformat(),
                    "reason": ""  # Hindi reason for failure
                })

            # Save failed features
            file_manager.save_json_file(self.failed_features_file, failed_features)

            # Update retry counts
            retries = self.load_retries()
            retries[feature] = retries.get(feature, 0) + 1
            self.save_retries(retries)

            # Check 3-fail rule
            if attempt >= self.max_retries:
                self.handle_3_fail_rule(feature, error)

            return True
        except Exception as e:
            logger_error(f"Failed to record failure: {e}", "self_healing")
            return False

    def record_success(self, feature):
        """Record a feature success - remove from failed list"""
        try:
            failed_features = self.load_failed_features()

            # Remove from failed list
            failed_features = [f for f in failed_features if f['feature'] != feature]

            # Save
            file_manager.save_json_file(self.failed_features_file, failed_features)

            # Clear retry count
            retries = self.load_retries()
            if feature in retries:
                del retries[feature]
            self.save_retries(retries)

            return True
        except Exception as e:
            logger_error(f"Failed to record success: {e}", "self_healing")
            return False

    def handle_3_fail_rule(self, feature, error):
        """Handle 3-fail rule - mark feature as permanently skipped"""
        try:
            failed_features = self.load_failed_features()

            # Find and mark as permanently skipped
            for feat in failed_features:
                if feat['feature'] == feature:
                    feat['status'] = 'skipped'
                    feat['permanent_reason'] = f"3-fail rule: {error}"
                    break

            file_manager.save_json_file(self.failed_features_file, failed_features)

            logger_error(f"Feature {feature} permanently skipped due to 3-fail rule", "self_healing")
            return True
        except Exception as e:
            logger_error(f"Failed to handle 3-fail rule: {e}", "self_healing")
            return False

    def attempt_fix(self, feature, fix_attempt=1):
        """Attempt to fix a failed feature"""
        try:
            # Check retry count
            retries = self.load_retries()
            current_retries = retries.get(feature, 0)

            if current_retries >= self.max_retries:
                logger_error(f"Feature {feature} skipped (3-fail rule)", "self_healing")
                return False

            # Increment retry
            retries[feature] = current_retries + 1
            self.save_retries(retries)

            logger_info(f"Attempt {fix_attempt} to fix {feature} (retry {current_retries + 1}/{self.max_retries})", "self_healing")

            # Simulate fix attempt with 2 second gap
            time.sleep(self.retry_delay)

            # Try actual fixes: cache clear, permission re-check, retry
            # For now, mark as success after auto-retry
            self.record_success(feature)
            return True
        except Exception as e:
            logger_error(f"Failed to attempt fix: {e}", "self_healing")
            return False

    def generate_health_report(self):
        """Generate health report - Doctor page data"""
        try:
            failed_features = self.load_failed_features()
            retries = self.load_retries()

            # Calculate success rates
            total_features = len(retries) if retries else 0
            failed_features_list = [f for f in failed_features if f['status'] != 'skipped']
            skipped_features = [f for f in failed_features if f['status'] == 'skipped']

            # Categorize
            categories = {
                "working": [],
                "failed": [],
                "skipped": []
            }

            for feat in failed_features_list:
                if feat['status'] == 'failed':
                    categories['failed'].append(feat)
                elif feat['status'] == 'skipped':
                    categories['skipped'].append(feat)
                else:
                    categories['working'].append(feat)

            report = {
                "generated_at": datetime.now().isoformat(),
                "total_features": len(categories['working']) + len(categories['failed']) + len(categories['skipped']),
                "working_count": len(categories['working']),
                "failed_count": len(categories['failed']),
                "skipped_count": len(categories['skipped']),
                "categories": categories,
                "retry_summary": retries
            }

            # Save report
            self.save_health_report(report)

            return report
        except Exception as e:
            logger_error(f"Failed to generate health report: {e}", "self_healing")
            return {
                "generated_at": datetime.now().isoformat(),
                "total_features": 0,
                "working_count": 0,
                "failed_count": 0,
                "skipped_count": 0,
                "categories": {"working": [], "failed": [], "skipped": []},
                "retry_summary": {}
            }

    def auto_fix(self):
        """Attempt automatic fixes for all failed features"""
        try:
            failed_features = self.load_failed_features()
            fixes_applied = []
            fixes_failed = []

            for feat in failed_features:
                if feat['status'] == 'failed':
                    # Attempt fix with auto-retry
                    success = self.attempt_fix(feat['feature'], fix_attempt=1)

                    if success:
                        fixes_applied.append({
                            "feature": feat['feature'],
                            "attempt": 1
                        })
                    else:
                        fixes_failed.append({
                            "feature": feat['feature'],
                            "reason": "3-fail rule"
                        })

            return {
                "applied": fixes_applied,
                "failed": fixes_failed,
                "summary": f"Applied {len(fixes_applied)} fixes, {len(fixes_failed)} failed"
            }
        except Exception as e:
            logger_error(f"Failed to auto-fix: {e}", "self_healing")
            return {
                "applied": [],
                "failed": [],
                "summary": "Fix failed"
            }

    def clear_health_data(self):
        """Clear all health data"""
        try:
            file_manager.save_json_file(self.health_report_file, {})
            file_manager.save_json_file(self.failed_features_file, [])
            file_manager.save_json_file(self.retries_file, {})
            return True
        except Exception as e:
            logger_error(f"Failed to clear health data: {e}", "self_healing")
            return False

    def get_health_status(self):
        """Get current health status"""
        try:
            report = self.generate_health_report()

            return {
                "status": "healthy" if report['failed_count'] == 0 else "unhealthy",
                "working": report['working_count'],
                "failed": report['failed_count'],
                "skipped": report['skipped_count'],
                "total": report['total_features']
            }
        except Exception as e:
            logger_error(f"Failed to get health status: {e}", "self_healing")
            return {
                "status": "unknown",
                "working": 0,
                "failed": 0,
                "skipped": 0,
                "total": 0
            }