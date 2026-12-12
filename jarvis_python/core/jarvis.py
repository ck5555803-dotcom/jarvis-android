"""
Core Jarvis Module
Main Jarvis AI assistant class
"""

import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime
from utils.logger import logger
from utils.file_manager import file_manager
from utils.permissions import permission_handler
from config.settings import settings
from config.data_limits import data_limit_manager
from services.self_healing import self_healing
from services.background_service import background_service
from services.overlay_manager import overlay_manager
from services.chat_history import chat_history_manager
from models.llm_model import llm_model
from models.memory import memory_manager


class Jarvis:
    """Main Jarvis AI Assistant class"""

    def __init__(self):
        self.name = "Jarvis"
        self.version = "1.0.0"
        self.is_running = False
        self.voice_mode = False
        self.chat_mode = False
        self.greeting_done = False

    def initialize(self) -> bool:
        """Initialize Jarvis"""
        try:
            # Create data directory
            os.makedirs("data", exist_ok=True)

            # Initialize memory
            memory_manager.initialize_memory()

            # Load settings
            settings.load_settings()

            # Check data limit
            data_limit_manager.check_and_reset_daily()

            logger.info("Jarvis initialized successfully", feature="jarvis")

            return True
        except Exception as e:
            logger.error(f"Failed to initialize Jarvis: {e}", feature="jarvis")
            return False

    def start(self) -> bool:
        """Start Jarvis"""
        try:
            if self.is_running:
                logger.warning("Jarvis is already running", feature="jarvis")
                return False

            # Check permissions
            missing = permission_handler.get_missing_permissions_simple()
            if missing:
                logger.warning(f"Missing permissions: {missing}", feature="jarvis")
                return False

            # Check data limit
            limit_status = data_limit_manager.get_limit_status()
            if limit_status['limit_exceeded']:
                logger.warning("Data limit exceeded, cannot start", feature="jarvis")
                return False

            # Initialize
            self.is_running = True
            self.voice_mode = settings.get('voice_mode', True)
            self.chat_mode = settings.get('chat_mode', True)

            # Load model
            if not llm_model.load_model():
                logger.warning("Model not loaded, will use offline mode", feature="jarvis")

            # Start background service
            background_service.start()

            # Enable overlay
            if settings.get('overlay_enabled', True):
                overlay_manager.enable()

            # Generate greeting
            self.generate_greeting()

            logger.info("Jarvis started successfully", feature="jarvis")
            return True
        except Exception as e:
            logger.error(f"Failed to start Jarvis: {e}", feature="jarvis")
            return False

    def stop(self) -> bool:
        """Stop Jarvis"""
        try:
            if not self.is_running:
                logger.warning("Jarvis is not running", feature="jarvis")
                return False

            # Disable overlay
            overlay_manager.disable()

            # Stop background service
            background_service.stop()

            # Unload model
            llm_model.unload_model()

            self.is_running = False
            self.voice_mode = False
            self.chat_mode = False
            self.greeting_done = False

            logger.info("Jarvis stopped successfully", feature="jarvis")
            return True
        except Exception as e:
            logger.error(f"Failed to stop Jarvis: {e}", feature="jarvis")
            return False

    def generate_greeting(self) -> str:
        """Generate initial greeting"""
        try:
            greeting = "Initialising Jarvis. Sir, main aapka AI assistant ban gaya. Aap mujhe 'Jarvis' bolke wake up kar sakte ho, aur 'band ho jao' bolke main band kar dunga."

            # Record to memory
            memory_manager.add_entry(greeting, type="greeting")

            # Log greeting
            logger.info("Jarvis greeting generated", feature="jarvis")

            return greeting
        except Exception as e:
            logger.error(f"Failed to generate greeting: {e}", feature="jarvis")
            return "Initialising Jarvis. Sir, main aapka AI assistant ban gaya."

    def process_command(self, command: str) -> str:
        """Process user command"""
        try:
            # Check if command is "Jarvis"
            if command.lower().strip() == "jarvis":
                return "Sir, main aapki service me hoon. Kya main aapko help kar sakta hun?"

            # Check if command is "band ho jao"
            if "band ho jao" in command.lower() or "band karo" in command.lower():
                self.stop()
                return "Sir, main band ho gaya. Aap mujhe 'Jarvis' bolke wapas wake up kar sakte ho."

            # Check if command is "chat mode" (feature 55)
            if "chat mode" in command.lower():
                self.chat_mode = True
                return "Sir, chat mode ON ho gaya. Aap mujhe likh kar baat kar sakte ho."

            # Check if command is "voice mode" (feature 55)
            if "voice mode" in command.lower():
                self.voice_mode = True
                return "Sir, voice mode ON ho gaya. Aap mujhe bol kar baat kar sakte ho."

            # Check if command is "chat history analysis" (feature 24)
            if "chat history analysis" in command.lower() or "chat analysis" in command.lower():
                analysis = chat_history_manager.analyze_chat_history()
                return f"Sir, chat analysis: {analysis['total_messages']} messages, {analysis['user_messages']} aapke, {analysis['jarvis_messages']} mere. Sentiment: {analysis['sentiment']}. Common topics: {', '.join([t[0] for t in analysis['common_topics'][:5]]) if analysis['common_topics'] else 'kuch nahi'}"

            # Check if command is "chat history list" or "history list" (feature 24)
            if "chat history list" in command.lower() or "history list" in command.lower():
                sessions = chat_history_manager.get_all_sessions()
                if sessions:
                    recent = sessions[-5:]
                    names = [s.get('name', 'Unknown') for s in recent]
                    return f"Sir, recent chats: {', '.join(names)}. Poori list dekhne ke liye History List button dabayein."
                return "Sir, abhi koi chat history nahi hai."

            # Check if command is "clear chat history"
            if "clear chat history" in command.lower() or "clear history" in command.lower():
                chat_history_manager.clear_current_session()
                return "Sir, current chat history clear ho gayi."

            # Check if command is "minimize"
            if "minimize" in command.lower():
                background_service.start()
                return "Sir, main minimise ho gaya. Background me kaam kar raha hun. 'Jarvis Kholu' button pe dabane se wapas aayega."

            # Check if command is "kholu"
            if "kholu" in command.lower() or "open" in command.lower():
                background_service.start()
                return "Sir, main ab open hoon."

            # Check if command is "health report"
            if "health report" in command.lower():
                health = self_healing.generate_health_report()
                return f"Sir, health report mil gayi. Working: {health['working_count']}, Failed: {health['failed_count']}, Skipped: {health['skipped_count']}"

            # Check if command is "self heal"
            if "self heal" in command.lower() or "auto fix" in command.lower():
                fix = self_healing.auto_fix()
                return f"Sir, {fix['summary']}. Applied: {len(fix['applied'])}, Failed: {len(fix['failed'])}"

            # Check if command is "check update"
            if "check update" in command.lower() or "update" in command.lower():
                return "Sir, update feature abhi Phase 2 me hai. Aage aate hue main update karunga."

            # Check if command is "data limit"
            if "data limit" in command.lower():
                limit_status = data_limit_manager.get_limit_status()
                return f"Sir, aaj ka data: {limit_status['used_mb']}MB / {limit_status['limit_mb']}MB. Bacha hua: {limit_status['remaining_mb']}MB."

            # Check if command is "memory"
            if "memory" in command.lower():
                summary = memory_manager.get_memory_summary()
                return f"Sir, memory me {summary['total_entries']} entries hain. Mistakes: {summary['total_mistakes']}, Learnings: {summary['total_learnings']}."

            # Check if command is "pending features"
            if "pending features" in command.lower():
                pending = self_healing.load_failed_features()
                if pending:
                    features = [f['feature'] for f in pending]
                    return f"Sir, pending features: {', '.join(features)}"
                return "Sir, koi pending feature nahi hai."

            # Check if command is "restart"
            if "restart" in command.lower():
                self.stop()
                self.start()
                return "Sir, main restart ho gaya."

            # Copy/Paste (feature 25) — Android clipboard, PC par seedha jawab
            if command.lower().startswith("copy karo"):
                from core.android_bridge import clipboard_copy
                text = command.split("karo", 1)[1].strip() if "karo" in command.lower() else ""
                if clipboard_copy(text):
                    return f"Sir, copy kar diya: {text[:60]}"
                return "Sir, copy sirf Android phone par hoga. Abhi main PC test mode me hoon."

            if "paste karo" in command.lower():
                from core.android_bridge import clipboard_paste
                text = clipboard_paste()
                if text is None:
                    return "Sir, paste sirf Android phone par hoga. Abhi main PC test mode me hoon."
                return f"Sir, clipboard me ye hai: {text[:150]}"

            # Torch (feature 35: phone chalao)
            if "torch on" in command.lower():
                from core.android_bridge import torch
                return "Sir, torch on kar diya." if torch(True) else "Sir, torch sirf Android phone par chalega. Abhi main PC test mode me hoon."

            if "torch off" in command.lower():
                from core.android_bridge import torch
                return "Sir, torch band kar diya." if torch(False) else "Sir, torch sirf Android phone par chalega. Abhi main PC test mode me hoon."

            # Volume (feature 35)
            if "volume badhao" in command.lower() or "volume up" in command.lower():
                from core.android_bridge import adjust_volume
                level = adjust_volume(1)
                if level is None:
                    return "Sir, volume sirf Android phone par badlega. Abhi main PC test mode me hoon."
                return f"Sir, volume badha diya. Ab level {level} hai."

            if "volume kam karo" in command.lower() or "volume down" in command.lower():
                from core.android_bridge import adjust_volume
                level = adjust_volume(-1)
                if level is None:
                    return "Sir, volume sirf Android phone par badlega. Abhi main PC test mode me hoon."
                return f"Sir, volume kam kar diya. Ab level {level} hai."

            # Default response
            return "Sir, main isse abhi samajh nahi pa raha. Please mujhe batayein kya karna hai."

        except Exception as e:
            logger.error(f"Failed to process command: {e}", feature="jarvis")
            return "Sir, main isse abhi samajh nahi pa raha. Error ho gayi hai."

    def get_status(self) -> Dict[str, Any]:
        """Get Jarvis status"""
        return {
            "running": self.is_running,
            "voice_mode": self.voice_mode,
            "chat_mode": self.chat_mode,
            "background_running": background_service.is_running(),
            "overlay_enabled": overlay_manager.is_enabled(),
            "model_loaded": llm_model.is_loaded(),
            "version": self.version,
            "name": self.name
        }

    def get_health_report(self) -> Dict[str, Any]:
        """Self-healing health report (Doctor page / CLI)"""
        return self_healing.generate_health_report()

    def self_heal(self) -> Dict[str, Any]:
        """Run auto-fix on all features"""
        return self_healing.auto_fix()

    def get_data_limit_status(self) -> Dict[str, Any]:
        """Today's data usage vs limit"""
        return data_limit_manager.get_limit_status()

    def get_memory_status(self) -> Dict[str, Any]:
        """Memory file summary"""
        return memory_manager.get_memory_summary()

    def get_pending_features(self) -> List[Dict[str, Any]]:
        """Features skipped under the 3-fail rule"""
        return self_healing.load_failed_features()


# Global Jarvis instance
jarvis = Jarvis()