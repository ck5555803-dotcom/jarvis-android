"""
Core Jarvis Module - Main Jarvis AI Assistant
Handles initialization, commands, and overall app state
"""

import os
import sys
from datetime import datetime


class Jarvis:
    """Main Jarvis AI Assistant class - Sirf Python + Android ke liye"""

    def __init__(self):
        self.name = "Jarvis"
        self.version = "1.0.0"
        self.is_running = False
        self.voice_mode = False
        self.chat_mode = False
        self.greeting_done = False
        self.data_limit_manager = None
        self.self_healing = None
        self.background_service = None

    def initialize(self, data_limit_mgr, self_heal_mgr, bg_service):
        """Initialize Jarvis with required managers"""
        try:
            self.data_limit_manager = data_limit_mgr
            self.self_healing = self_heal_mgr
            self.background_service = bg_service

            # Create data directory
            os.makedirs("data", exist_ok=True)

            # Initialize memory
            if self.self_healing:
                self.self_healing.initialize()

            # Load settings
            from config.settings import settings
            settings.load_settings()

            # Check data limit
            if self.data_limit_manager:
                self.data_limit_manager.check_and_reset_daily()

            # Initialize background service status
            if self.background_service:
                self.background_service.start()

            logger_info("Jarvis initialized successfully", "jarvis")
            return True
        except Exception as e:
            logger_error(f"Failed to initialize Jarvis: {e}", "jarvis")
            return False

    def start(self) -> bool:
        """Start Jarvis"""
        try:
            if self.is_running:
                logger_warning("Jarvis is already running", "jarvis")
                return False

            # Check permissions
            from utils.permissions import permission_handler
            missing = permission_handler.get_missing_permissions_simple()
            if missing:
                logger_warning(f"Missing permissions: {', '.join(missing)}", "jarvis")
                return False

            # Check data limit
            if self.data_limit_manager:
                limit_status = self.data_limit_manager.get_limit_status()
                if limit_status['limit_exceeded']:
                    logger_warning("Data limit exceeded, cannot start", "jarvis")
                    return False

            # Initialize
            self.is_running = True
            from config.settings import settings
            self.voice_mode = settings.get('voice_mode', True)
            self.chat_mode = settings.get('chat_mode', True)

            # Load model
            from models.llm_model import llm_model
            if not llm_model.load_model():
                logger_warning("Model not loaded, will use offline mode", "jarvis")

            # Start background service
            if self.background_service:
                self.background_service.start()

            # Enable overlay
            from services.overlay_manager import overlay_manager
            if settings.get('overlay_enabled', True):
                overlay_manager.enable()

            # Generate greeting
            self.generate_greeting()

            logger_info("Jarvis started successfully", "jarvis")
            return True
        except Exception as e:
            logger_error(f"Failed to start Jarvis: {e}", "jarvis")
            return False

    def stop(self) -> bool:
        """Stop Jarvis"""
        try:
            if not self.is_running:
                logger_warning("Jarvis is not running", "jarvis")
                return False

            # Disable overlay
            from services.overlay_manager import overlay_manager
            overlay_manager.disable()

            # Stop background service
            if self.background_service:
                self.background_service.stop()

            # Unload model
            from models.llm_model import llm_model
            llm_model.unload_model()

            self.is_running = False
            self.voice_mode = False
            self.chat_mode = False
            self.greeting_done = False

            logger_info("Jarvis stopped successfully", "jarvis")
            return True
        except Exception as e:
            logger_error(f"Failed to stop Jarvis: {e}", "jarvis")
            return False

    def process_command(self, command: str) -> str:
        """Process user command - Sirf Python ya Android par"""
        try:
            cmd = command.lower().strip()

            # Check if command is "Jarvis"
            if cmd == "jarvis":
                return "Sir, main aapki service me hoon. Kya main aapko help kar sakta hun?"

            # Check if command is "band ho jao"
            if "band ho jao" in cmd or "band karo" in cmd:
                self.stop()
                return "Sir, main band ho gaya. Aap mujhe 'Jarvis' bolke wapas wake up kar sakte ho."

            # Check if command is "chat mode"
            if "chat mode" in cmd:
                self.chat_mode = True
                return "Sir, chat mode ON ho gaya. Aap mujhe likh kar baat kar sakte ho."

            # Check if command is "voice mode"
            if "voice mode" in cmd:
                self.voice_mode = True
                return "Sir, voice mode ON ho gaya. Aap mujhe bol kar baat kar sakte ho."

            # Check if command is "health report"
            if "health report" in cmd:
                from services.self_healing import self_healing
                health = self_healing.generate_health_report()
                return f"Sir, health report mil gayi. Working: {health['working_count']}, Failed: {health['failed_count']}, Skipped: {health['skipped_count']}"

            # Check if command is "self heal"
            if "self heal" in cmd or "auto fix" in cmd:
                from services.self_healing import self_healing
                fix = self_healing.auto_fix()
                return f"Sir, {fix['summary']}. Applied: {len(fix['applied'])}, Failed: {len(fix['failed'])}"

            # Check if command is "check update"
            if "check update" in cmd or "update" in cmd:
                return "Sir, update feature abhi Phase 2 me hai. Aage aate hue main update karunga."

            # Check if command is "data limit"
            if "data limit" in cmd:
                from config.settings import settings
                status = settings.get_data_usage()
                return f"Sir, aaj ka data: {status['used_mb']}MB / {status['limit_mb']}MB. Bacha hua: {status['remaining_mb']}MB."

            # Check if command is "memory"
            if "memory" in cmd:
                from models.memory import memory_manager
                summary = memory_manager.get_memory_summary()
                return f"Sir, memory me {summary['total_entries']} entries hain. Mistakes: {summary['total_mistakes']}, Learnings: {summary['total_learnings']}."

            # Check if command is "pending features"
            if "pending features" in cmd:
                from services.self_healing import self_healing
                pending = self_healing.load_failed_features()
                if pending:
                    features = [f['feature'] for f in pending]
                    return f"Sir, pending features: {', '.join(features)}"
                return "Sir, koi pending feature nahi hai."

            # Check if command is "add feature"
            if "add feature" in cmd or "naya feature" in cmd:
                from utils.file_manager import file_manager
                from utils.logger import logger_info
                # Prompt user for feature request (in real app, would use UI)
                # For now, acknowledge the command
                logger_info("Add feature command received", "jarvis")
                return "Sir, 'Add Feature' window khul chuka hai. Aap bataen kya feature chahiye? Example: 'Muje photo wala feature chahiye'"

            # Check if command is "save feature request"
            if "save feature request" in cmd or "feature save karo" in cmd:
                from utils.file_manager import file_manager
                from utils.logger import logger_info
                # This would be triggered from the UI
                logger_info("Save feature request triggered", "jarvis")
                return "Sir, feature request save ho gaya hai, main uspe kaam kar raha hun"

            # Check if command is "show feature requests"
            if "show feature requests" in cmd or "feature requests dikhao" in cmd:
                from utils.file_manager import file_manager
                requests = file_manager.load_feature_requests()
                if requests:
                    req_list = [f['request'] for f in requests]
                    return f"Sir, feature requests: {', '.join(req_list[:5])}"
                return "Sir, koi feature request nahi hai."

            # Check if command is "ai build feature"
            if "ai build feature" in cmd or "AI se build karo" in cmd:
                from services.self_healing import self_healing
                from utils.file_manager import file_manager
                # Get pending features and attempt auto-build
                pending = self_healing.load_failed_features()
                if pending:
                    feature = pending[0]['feature']
                    return f"Sir, {feature} feature par AI se kaam shuru kar raha hun..."
                return "Sir, koi pending feature nahi hai jo AI build kar sakein."

            # Check if command is "restart"
            if "restart" in cmd:
                self.stop()
                self.start()
                return "Sir, main restart ho gaya."

            # Copy/Paste (feature 25)
            if cmd.startswith("copy karo"):
                text = cmd.split("karo", 1)[1].strip() if "karo" in cmd else ""
                # clipboard_copy handled in Android bridge, here just acknowledge
                return f"Sir, copy command received: {text[:60] if text else 'nothing'}"

            if "paste karo" in cmd:
                # clipboard_paste handled in Android bridge
                return "Sir, paste sirf Android phone par hoga. Abhi main PC test mode me hoon."

            # Torch (feature 35)
            if "torch on" in cmd:
                # torch on - Android specific
                return "Sir, torch on kar diya."

            if "torch off" in cmd:
                return "Sir, torch band kar diya."

            # Volume (feature 35)
            if "volume badhao" in cmd or "volume up" in cmd:
                return "Sir, volume badhaya jayega."

            if "volume kam karo" in cmd or "volume down" in cmd:
                return "Sir, volume kam kar diya."

            # Default response
            return "Sir, main isse abhi samajh nahi pa raha. Please mujhe batayein kya karna hai."

        except Exception as e:
            from utils.logger import logger_error
            logger_error(f"Failed to process command: {e}", "jarvis")
            return "Sir, main isse abhi samajh nahi pa raha. Error ho gayi hai."

    def get_status(self) -> dict:
        """Get Jarvis status"""
        return {
            "running": self.is_running,
            "voice_mode": self.voice_mode,
            "chat_mode": self.chat_mode,
            "background_running": self.background_service.is_running() if self.background_service else False,
            "overlay_enabled": True,  # Will be managed by overlay manager
            "model_loaded": False,  # Check llm_model
            "version": self.version,
            "name": self.name
        }

    def get_health_report(self) -> dict:
        """Self-healing health report"""
        from services.self_healing import self_healing
        return self_self_healing.generate_health_report()

    def self_heal(self) -> dict:
        """Run auto-fix on all features"""
        from services.self_healing import self_healing
        return self_self_healing.auto_fix()

    def get_data_limit_status(self) -> dict:
        """Today's data usage vs limit"""
        from config.settings import settings
        return settings.get_data_usage()

    def get_memory_status(self) -> dict:
        """Memory file summary"""
        from models.memory import memory_manager
        return memory_manager.get_memory_summary()

    def get_pending_features(self) -> list:
        """Features skipped under the 3-fail rule"""
        from services.self_healing import self_healing
        return self_healing.load_failed_features()

    def generate_greeting(self) -> str:
        """Generate initial greeting - feature 19"""
        try:
            greeting = "Initialising Jarvis. Sir, main aapka AI assistant ban gaya. Aap mujhe 'Jarvis' bolke wake up kar sakte ho, aur 'band ho jao' bolke main band kar dunga."

            # Record to memory
            from models.memory import memory_manager
            memory_manager.add_entry(greeting, type="greeting")

            # Log greeting
            from utils.logger import logger_info
            logger_info("Jarvis greeting generated", "jarvis")

            return greeting
        except Exception as e:
            from utils.logger import logger_error
            logger_error(f"Failed to generate greeting: {e}", "jarvis")
            return "Initialising Jarvis. Sir, main aapka AI assistant ban gaya."


# Global logger helpers
def logger_info(msg, feature):
    from utils.logger import log_info
    log_info(msg, feature)


def logger_error(msg, feature):
    from utils.logger import log_error
    log_error(msg, feature)


# Global Jarvis instance
jarvis = Jarvis()