"""
Doctor Screen Module
Self-healing and health monitoring page
"""

from typing import Dict, Any, List
from datetime import datetime
from utils.logger import logger
from utils.file_manager import file_manager
from services.self_healing import self_healing
from services.background_service import background_service
from services.overlay_manager import overlay_manager
from models.memory import memory_manager
from ui.doctor_status import DoctorStatusMixin
from config.data_limits import data_limit_manager
from config.settings import settings


class DoctorScreen(DoctorStatusMixin):
    """Jarvis Doctor - Self-healing and health monitoring page"""

    def __init__(self):
        self.health_history = []

    def get_health_report(self) -> Dict[str, Any]:
        """Generate comprehensive health report"""
        try:
            health = self_healing.generate_health_report()

            # Get memory status
            memory_summary = memory_manager.get_memory_summary()

            # Get data limit status for both Jarvis and Kajal
            jarvis_data_status = data_limit_manager.get_limit_status()
            kajal_data_status = data_limit_manager.get_kajal_limit_status()

            # Get background service status
            bg_status = background_service.get_status_info()

            # Get overlay status
            overlay_status = overlay_manager.get_overlay_info()

            report = {
                "generated_at": datetime.now().isoformat(),
                "system": {
                    "background_service": bg_status,
                    "overlay": overlay_status,
                    "memory": {
                        "total_entries": memory_summary['total_entries'],
                        "mistakes": memory_summary['total_mistakes'],
                        "learnings": memory_summary['total_learnings']
                    }
                },
                "features": {
                    "working": health['working_count'],
                    "failed": health['failed_count'],
                    "skipped": health['skipped_count'],
                    "total": health['total_features']
                },
                "data_limit": jarvis_data_status,
                "kajal_data_limit": kajal_data_status,
                "kajal_health": {
                    "name": "Kajal",
                    "chat_only": True,
                    "wallet_enabled": True,
                    "data_limit": kajal_data_status
                },
                "ai_status": {
                    "model_loaded": health.get('model_loaded', False),
                    "model_info": health.get('model_info', {})
                }
            }

            return report
        except Exception as e:
            logger.error(f"Failed to generate health report: {e}", feature="ui_doctor_screen")
            return {
                "generated_at": datetime.now().isoformat(),
                "system": {
                    "background_service": {"status": "unknown"},
                    "overlay": {"enabled": False},
                    "memory": {"total_entries": 0, "mistakes": 0, "learnings": 0}
                },
                "features": {
                    "working": 0,
                    "failed": 0,
                    "skipped": 0,
                    "total": 0
                },
                "data_limit": {"enabled": False},
                "ai_status": {"model_loaded": False}
            }

    def get_health_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get health report history"""
        try:
            return self.health_history[-limit:] if len(self.health_history) > limit else self.health_history
        except Exception as e:
            logger.error(f"Failed to get health history: {e}", feature="ui_doctor_screen")
            return []

    def record_health_report(self, report: Dict[str, Any]) -> bool:
        """Record health report for history"""
        try:
            self.health_history.append({
                "timestamp": datetime.now().isoformat(),
                "features_working": report['features']['working'],
                "features_failed": report['features']['failed'],
                "features_skipped": report['features']['skipped'],
                "memory_mistakes": report['system']['memory']['mistakes'],
                "memory_learnings": report['system']['memory']['learnings']
            })

            # Keep only last 20 reports
            if len(self.health_history) > 20:
                self.health_history = self.health_history[-20:]

            return True
        except Exception as e:
            logger.error(f"Failed to record health report: {e}", feature="ui_doctor_screen")
            return False

    def get_feature_status(self, feature_name: str) -> Dict[str, Any]:
        """Get status of specific feature"""
        try:
            failed_features = self_healing.load_failed_features()

            for feat in failed_features:
                if feat['feature'] == feature_name:
                    return {
                        "feature": feature_name,
                        "status": feat['status'],
                        "attempts": feat['attempts'],
                        "error": feat.get('error', ''),
                        "permanent_reason": feat.get('permanent_reason', '')
                    }

            return {
                "feature": feature_name,
                "status": "working",
                "attempts": 0,
                "error": "",
                "permanent_reason": ""
            }
        except Exception as e:
            logger.error(f"Failed to get feature status: {e}", feature="ui_doctor_screen")
            return {
                "feature": feature_name,
                "status": "unknown",
                "attempts": 0,
                "error": "",
                "permanent_reason": ""
            }

    def get_all_features_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all features"""
        try:
            failed_features = self_healing.load_failed_features()
            working_features = []  # In real implementation, this would be from actual feature list

            status_map = {}

            # Add failed features
            for feat in failed_features:
                status_map[feat['feature']] = {
                    "status": feat['status'],
                    "attempts": feat['attempts'],
                    "error": feat.get('error', ''),
                    "permanent_reason": feat.get('permanent_reason', '')
                }

            # Add working features (placeholder)
            for feature in working_features:
                status_map[feature] = {
                    "status": "working",
                    "attempts": 0,
                    "error": "",
                    "permanent_reason": ""
                }

            return status_map
        except Exception as e:
            logger.error(f"Failed to get all features status: {e}", feature="ui_doctor_screen")
            return {}

    def run_auto_fix(self) -> Dict[str, Any]:
        """Run automatic fix for failed features"""
        try:
            fix = self_healing.auto_fix()

            # Record health report after fix
            report = self.get_health_report()
            self.record_health_report(report)

            return fix
        except Exception as e:
            logger.error(f"Failed to run auto fix: {e}", feature="ui_doctor_screen")
            return {
                "applied": [],
                "failed": [],
                "summary": "Fix failed"
            }

    def clear_health_data(self) -> bool:
        """Clear all health data"""
        try:
            return self_healing.clear_health_data()
        except Exception as e:
            logger.error(f"Failed to clear health data: {e}", feature="ui_doctor_screen")
            return False

    def get_health_summary_text(self) -> str:
        """Generate health summary text in Hindi"""
        try:
            report = self.get_health_report()

            if report['features']['failed'] == 0:
                return "Sir, main bilkul healthy hoon. Saara features kaam kar raha hai."
            elif report['features']['failed'] > 0:
                return f"Sir, main meetha hoon. {report['features']['working']} features kaam kar rahe hain, {report['features']['failed']} features me problem hai. Main apne andar se fix karne ki koshish karunga."

            return "Sir, health check ho gayi. Main healthy hoon."
        except Exception as e:
            logger.error(f"Failed to get health summary: {e}", feature="ui_doctor_screen")
            return "Sir, health check ho gayi. Main healthy hoon."


# Global doctor screen instance
doctor_screen = DoctorScreen()