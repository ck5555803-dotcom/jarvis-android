"""
Main Screen Module
Primary chat interface
"""

from datetime import datetime
from typing import Dict, Any, List
from utils.logger import logger
from utils.file_manager import file_manager
from config.settings import settings
from config.data_limits import data_limit_manager
from models.memory import memory_manager


class MainScreen:
    """Main chat interface for Jarvis"""

    def __init__(self):
        self.chat_history = []
        self.feature_buttons = []

    def load_chat_history(self) -> List[Dict[str, Any]]:
        """Load chat history"""
        try:
            self.chat_history = file_manager.load_chat_history()
            return self.chat_history
        except Exception as e:
            logger.error(f"Failed to load chat history: {e}", feature="ui_main_screen")
            return []

    def save_chat_history(self) -> bool:
        """Save chat history"""
        try:
            return file_manager.save_chat_history(self.chat_history)
        except Exception as e:
            logger.error(f"Failed to save chat history: {e}", feature="ui_main_screen")
            return False

    def add_message(self, message: str, sender: str = "user") -> bool:
        """Add message to chat"""
        try:
            self.chat_history.append({
                "message": message,
                "sender": sender,
                "timestamp": datetime.now().isoformat()
            })

            return self.save_chat_history()
        except Exception as e:
            logger.error(f"Failed to add message: {e}", feature="ui_main_screen")
            return False

    def get_chat_messages(self) -> List[Dict[str, Any]]:
        """Get all chat messages"""
        return self.chat_history

    def get_recent_messages(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent messages"""
        return self.chat_history[-limit:] if len(self.chat_history) > limit else self.chat_history

    def clear_chat_history(self) -> bool:
        """Clear chat history"""
        try:
            self.chat_history = []
            return self.save_chat_history()
        except Exception as e:
            logger.error(f"Failed to clear chat history: {e}", feature="ui_main_screen")
            return False

    def get_ui_layout(self) -> Dict[str, Any]:
        """Get UI layout configuration"""
        return {
            "chat_interface": {
                "messages_area": "scrollable",
                "input_area": "text_input",
                "voice_button": "prominent",
                "chat_mode_button": "visible"
            },
            "data_meter": {
                "enabled": settings.get('data_limit_enabled', True),
                "location": "top",
                "style": "progress_bar"
            },
            "memory_indicator": {
                "enabled": True,
                "location": "top_right",
                "show_count": True
            },
            "features": {
                "voice_mode": settings.get('voice_mode', True),
                "chat_mode": settings.get('chat_mode', True),
                "auto_response": settings.get('auto_response', True)
            }
        }

    def get_voice_button_style(self) -> Dict[str, Any]:
        """Get voice button styling"""
        return {
            "enabled": settings.get('voice_mode', True),
            "style": "circular",
            "color": "primary",
            "icon": "mic",
            "animation": "pulse"
        }

    def get_chat_mode_button_style(self) -> Dict[str, Any]:
        """Get chat mode button styling"""
        return {
            "enabled": settings.get('chat_mode', True),
            "style": "text_button",
            "text": "Chat Mode",
            "toggle": True
        }

    def get_data_usage_display(self) -> Dict[str, Any]:
        """Get data usage display information"""
        if not settings.get('data_limit_enabled', True):
            return {"enabled": False}

        limit_status = data_limit_manager.get_limit_status()
        return {
            "enabled": True,
            "used_mb": limit_status['used_mb'],
            "limit_mb": limit_status['limit_mb'],
            "remaining_mb": limit_status['remaining_mb'],
            "percentage": limit_status['percentage'],
            "warning_threshold": 80,
            "status": "warning" if limit_status['percentage'] >= 80 else "ok"
        }

    def get_memory_display(self) -> Dict[str, Any]:
        """Get memory display information"""
        summary = memory_manager.get_memory_summary()
        return {
            "total_entries": summary['total_entries'],
            "mistakes": summary['total_mistakes'],
            "learnings": summary['total_learnings'],
            "recent_entries": summary['recent_entries']
        }

    def get_initial_greeting(self) -> str:
        """Get initial greeting message"""
        return "Sir, main aapka AI assistant ban gaya. Aap mujhe 'Jarvis' bolke wake up kar sakte ho, aur 'band ho jao' bolke main band kar dunga."


# Global main screen instance
main_screen = MainScreen()