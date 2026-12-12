"""
Chat History Management Module
Handles chat history storage, analysis, and retrieval
Part of features: Chat History Ka Analysis, Text Chat
Analysis methods: services/chat_analysis.py (ChatAnalysisMixin)
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from utils.file_manager import file_manager
from models.memory import memory_manager
from services.chat_analysis import ChatAnalysisMixin


class ChatHistoryManager(ChatAnalysisMixin):
    """Manages chat history and analysis"""

    def __init__(self):
        self.chat_history_file = "data/chat_history.json"
        self.chat_sessions_file = "data/chat_sessions.json"
        self.current_session_id = None
        self.current_chat = []
        self.sessions = []
        self.max_history_per_session = 100

    def load_chat_history(self) -> List[Dict[str, Any]]:
        """Load all chat history"""
        data = file_manager.load_json_file(self.chat_history_file)
        return data if isinstance(data, list) else []

    def save_chat_history(self, history: List[Dict[str, Any]]) -> bool:
        """Save chat history"""
        return file_manager.save_json_file(self.chat_history_file, history)

    def load_chat_sessions(self) -> List[Dict[str, Any]]:
        """Load chat sessions list"""
        data = file_manager.load_json_file(self.chat_sessions_file)
        return data if isinstance(data, list) else []

    def save_chat_sessions(self, sessions: List[Dict[str, Any]]) -> bool:
        """Save chat sessions"""
        return file_manager.save_json_file(self.chat_sessions_file, sessions)

    def start_new_session(self, session_name: str = None) -> str:
        """Start a new chat session"""
        try:
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            if session_name is None:
                session_name = f"Chat {datetime.now().strftime('%d %b %Y %H:%M')}"

            session = {
                "session_id": session_id,
                "name": session_name,
                "started_at": datetime.now().isoformat(),
                "last_active": datetime.now().isoformat(),
                "message_count": 0,
                "is_active": True
            }

            sessions = self.load_chat_sessions()

            for s in sessions:
                s['is_active'] = False

            sessions.append(session)
            self.save_chat_sessions(sessions)

            self.current_session_id = session_id
            self.current_chat = []

            logger.info(f"New chat session started: {session_id}", feature="chat_history")
            return session_id
        except Exception as e:
            logger.error(f"Failed to start new session: {e}", feature="chat_history")
            return ""

    def add_message(self, message: str, sender: str, session_id: str = None) -> bool:
        """Add message to current session"""
        try:
            if session_id is None:
                session_id = self.current_session_id

            if session_id is None:
                session_id = self.start_new_session()

            message_entry = {
                "message": message,
                "sender": sender,
                "timestamp": datetime.now().isoformat(),
                "session_id": session_id
            }

            self.current_chat.append(message_entry)

            sessions = self.load_chat_sessions()
            for s in sessions:
                if s['session_id'] == session_id:
                    s['last_active'] = datetime.now().isoformat()
                    s['message_count'] = s.get('message_count', 0) + 1
                    s['is_active'] = True
                    break

            self.save_chat_sessions(sessions)

            history = self.load_chat_history()
            history.append(message_entry)
            self.save_chat_history(history)

            memory_manager.add_entry(f"{sender}: {message}", type="chat")

            return True
        except Exception as e:
            logger.error(f"Failed to add message: {e}", feature="chat_history")
            return False

    def get_current_session_messages(self) -> List[Dict[str, Any]]:
        """Get messages for current session"""
        return self.current_chat

    def get_session_messages(self, session_id: str) -> List[Dict[str, Any]]:
        """Get messages for a specific session"""
        try:
            history = self.load_chat_history()
            return [m for m in history if m.get('session_id') == session_id]
        except Exception as e:
            logger.error(f"Failed to get session messages: {e}", feature="chat_history")
            return []

    def get_all_sessions(self) -> List[Dict[str, Any]]:
        """Get all chat sessions"""
        return self.load_chat_sessions()

    def get_active_session(self) -> Optional[Dict[str, Any]]:
        """Get currently active session"""
        try:
            sessions = self.load_chat_sessions()
            for s in sessions:
                if s.get('is_active', False):
                    return s
            return None
        except Exception as e:
            logger.error(f"Failed to get active session: {e}", feature="chat_history")
            return None

    def switch_session(self, session_id: str) -> bool:
        """Switch to a different session"""
        try:
            sessions = self.load_chat_sessions()

            for s in sessions:
                s['is_active'] = False

            for s in sessions:
                if s['session_id'] == session_id:
                    s['is_active'] = True
                    break

            self.save_chat_sessions(sessions)

            self.current_session_id = session_id
            self.current_chat = self.get_session_messages(session_id)

            return True
        except Exception as e:
            logger.error(f"Failed to switch session: {e}", feature="chat_history")
            return False

    def delete_session(self, session_id: str) -> bool:
        """Delete a chat session"""
        try:
            sessions = self.load_chat_sessions()
            sessions = [s for s in sessions if s['session_id'] != session_id]
            self.save_chat_sessions(sessions)

            history = self.load_chat_history()
            history = [m for m in history if m.get('session_id') != session_id]
            self.save_chat_history(history)

            if self.current_session_id == session_id:
                self.current_session_id = None
                self.current_chat = []
                self.start_new_session()

            return True
        except Exception as e:
            logger.error(f"Failed to delete session: {e}", feature="chat_history")
            return False

    def clear_current_session(self) -> bool:
        """Clear current session messages"""
        try:
            self.current_chat = []

            if self.current_session_id:
                sessions = self.load_chat_sessions()
                for s in sessions:
                    if s['session_id'] == self.current_session_id:
                        s['message_count'] = 0
                        s['last_active'] = datetime.now().isoformat()
                        break
                self.save_chat_sessions(sessions)

            history = self.load_chat_history()
            history = [m for m in history if m.get('session_id') != self.current_session_id]
            self.save_chat_history(history)

            return True
        except Exception as e:
            logger.error(f"Failed to clear current session: {e}", feature="chat_history")
            return False

    def search_messages(self, query: str, session_id: str = None) -> List[Dict[str, Any]]:
        """Search messages by text query"""
        try:
            if session_id:
                messages = self.get_session_messages(session_id)
            else:
                messages = self.load_chat_history()

            query_lower = query.lower()
            results = [
                m for m in messages
                if query_lower in m.get('message', '').lower()
            ]
            return results
        except Exception as e:
            logger.error(f"Failed to search messages: {e}", feature="chat_history")
            return []

    def get_recent_messages(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get most recent messages across all sessions"""
        try:
            history = self.load_chat_history()
            return history[-limit:] if len(history) > limit else history
        except Exception as e:
            logger.error(f"Failed to get recent messages: {e}", feature="chat_history")
            return []

    def get_message_count_by_date(self) -> Dict[str, int]:
        """Get message count grouped by date"""
        try:
            history = self.load_chat_history()
            date_counts = {}
            for m in history:
                timestamp = m.get('timestamp', '')
                if timestamp:
                    date_str = timestamp[:10]  # YYYY-MM-DD
                    date_counts[date_str] = date_counts.get(date_str, 0) + 1
            return date_counts
        except Exception as e:
            logger.error(f"Failed to get message count by date: {e}", feature="chat_history")
            return {}

    def archive_old_sessions(self, days_to_keep: int = 30) -> int:
        """Archive sessions older than specified days"""
        try:
            from datetime import datetime, timedelta
            cutoff = datetime.now() - timedelta(days=days_to_keep)
            cutoff_str = cutoff.isoformat()

            sessions = self.load_chat_sessions()
            archived = 0

            for s in sessions:
                if s.get('started_at', '') < cutoff_str and s.get('is_active', False) == False:
                    s['archived'] = True
                    archived += 1

            self.save_chat_sessions(sessions)
            return archived
        except Exception as e:
            logger.error(f"Failed to archive old sessions: {e}", feature="chat_history")
            return 0


# Global chat history manager instance
chat_history_manager = ChatHistoryManager()
