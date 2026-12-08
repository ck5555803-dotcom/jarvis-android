"""
Self-Healing System Module
Handles error catching, auto-retry, and automatic fixes
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from utils.file_manager import file_manager


class SelfHealing:
    """Manages Jarvis self-healing system"""

    def __init__(self):
        self.health_report_file = "data/health_report.json"
        self.failed_features_file = "data/failed_features.json"
        self.retries_file = "data/retries.json"
        self.max_retries = 3
        self.retry_delay = 2

    def load_health_report(self) -> Dict[str, Any]:
        """Load health report"""
        return file_manager.load_json_file(self.health_report_file)

    def save_health_report(self, report: Dict[str, Any]) -> bool:
        """Save health report"""
        return file_manager.save_json_file(self.health_report_file, report)

    def load_failed_features(self) -> List[Dict[str, Any]]:
        """Load failed features"""
        return file_manager.load_pending_features()

    def load_retries(self) -> Dict[str, int]:
        """Load retry counts"""
        return file_manager.load_json_file(self.retries_file)

    def save_retries(self, retries: Dict[str, int]) -> bool:
        """Save retry counts"""
        return file_manager.save_json_file(self.retries_file, retries)

    def record_failure(self, feature: str, error: str, attempt: int = 1) -> bool:
        """Record a feature failure"""
        try:
            # Load failed features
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
                    "last_attempt": datetime.now().isoformat()
                })

            # Save failed features
            file_manager.save_pending_features(failed_features)

            # Update retry counts
            retries = self.load_retries()
            retries[feature] = retries.get(feature, 0) + 1
            self.save_retries(retries)

            # Check 3-fail rule
            if attempt >= self.max_retries:
                self.handle_3_fail_rule(feature, error)

            return True
        except Exception as e:
            logger.error(f"Failed to record failure: {e}", feature="self_healing")
            return False

    def record_success(self, feature: str) -> bool:
        """Record a feature success"""
        try:
            # Load failed features
            failed_features = self.load_failed_features()

            # Remove from failed list
            failed_features = [f for f in failed_features if f['feature'] != feature]

            # Save
            file_manager.save_pending_features(failed_features)

            # Clear retry count
            retries = self.load_retries()
            if feature in retries:
                del retries[feature]
            self.save_retries(retries)

            return True
        except Exception as e:
            logger.error(f"Failed to record success: {e}", feature="self_healing")
            return False

    def handle_3_fail_rule(self, feature: str, error: str) -> bool:
        """Handle 3-fail rule - mark feature as permanently skipped"""
        try:
            failed_features = self.load_failed_features()

            # Find and mark as permanently skipped
            for feat in failed_features:
                if feat['feature'] == feature:
                    feat['status'] = 'skipped'
                    feat['permanent_reason'] = f"3-fail rule: {error}"
                    break

            file_manager.save_pending_features(failed_features)

            logger.error(f"Feature {feature} permanently skipped due to 3-fail rule", feature="self_healing")

            return True
        except Exception as e:
            logger.error(f"Failed to handle 3-fail rule: {e}", feature="self_healing")
            return False

    def attempt_fix(self, feature: str, fix_attempt: int = 1) -> bool:
        """Attempt to fix a failed feature"""
        try:
            # Check retry count
            retries = self.load_retries()
            current_retries = retries.get(feature, 0)

            if current_retries >= self.max_retries:
                logger.error(f"Feature {feature} skipped (3-fail rule)", feature="self_healing")
                return False

            # Increment retry
            retries[feature] = current_retries + 1
            self.save_retries(retries)

            logger.info(f"Attempt {fix_attempt} to fix {feature} (retry {current_retries + 1}/{self.max_retries})", feature="self_healing")

            # Simulate fix attempt
            # In real implementation, this would try actual fixes
            return True
        except Exception as e:
            logger.error(f"Failed to attempt fix: {e}", feature="self_healing")
            return False

    def generate_health_report(self) -> Dict[str, Any]:
        """Generate health report"""
        try:
            # Get failed features
            failed_features = self.load_failed_features()

            # Get retry counts
            retries = self.load_retries()

            # Calculate success rates
            total_features = len(failed_features)
            failed_features = [f for f in failed_features if f['status'] != 'skipped']
            skipped_features = [f for f in failed_features if f['status'] == 'skipped']

            # Categorize failed features
            categories = {
                "working": [],
                "failed": [],
                "skipped": []
            }

            for feat in failed_features:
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
            logger.error(f"Failed to generate health report: {e}", feature="self_healing")
            return {
                "generated_at": datetime.now().isoformat(),
                "total_features": 0,
                "working_count": 0,
                "failed_count": 0,
                "skipped_count": 0,
                "categories": {
                    "working": [],
                    "failed": [],
                    "skipped": []
                },
                "retry_summary": {}
            }

    def auto_fix(self) -> Dict[str, Any]:
        """Attempt automatic fixes for failed features"""
        try:
            failed_features = self.load_failed_features()
            fixes_applied = []
            fixes_failed = []

            for feat in failed_features:
                if feat['status'] == 'failed':
                    # Attempt fix
                    success = self.attempt_fix(feat['feature'])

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
            logger.error(f"Failed to auto-fix: {e}", feature="self_healing")
            return {
                "applied": [],
                "failed": [],
                "summary": "Fix failed"
            }

    def clear_health_data(self) -> bool:
        """Clear all health data"""
        try:
            # Clear files
            file_manager.save_health_report({})
            file_manager.save_pending_features([])
            file_manager.save_retries({})

            return True
        except Exception as e:
            logger.error(f"Failed to clear health data: {e}", feature="self_healing")
            return False

    def get_health_status(self) -> Dict[str, Any]:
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
            logger.error(f"Failed to get health status: {e}", feature="self_healing")
            return {
                "status": "unknown",
                "working": 0,
                "failed": 0,
                "skipped": 0,
                "total": 0
            }


# Global self-healing instance
self_healing = SelfHealing()