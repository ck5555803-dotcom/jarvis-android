"""
Chat Analysis Mixin
History analysis, learnings, export, summary
(chat_history.py se split — storage/session methods wahan hain).
"""

import json
from typing import Dict, Any, List
from utils.logger import logger


class ChatAnalysisMixin:
    """Analysis methods ChatHistoryManager ke liye (self par storage methods expect karta hai)."""

    def analyze_chat_history(self, session_id: str = None) -> Dict[str, Any]:
        """Analyze chat history for patterns and learning"""
        try:
            if session_id is None:
                session_id = self.current_session_id

            messages = self.get_session_messages(session_id) if session_id else self.load_chat_history()

            if not messages:
                return {
                    "total_messages": 0,
                    "user_messages": 0,
                    "jarvis_messages": 0,
                    "common_topics": [],
                    "sentiment": "neutral",
                    "analysis": "No messages to analyze"
                }

            user_messages = [m for m in messages if m.get('sender') == 'user']
            jarvis_messages = [m for m in messages if m.get('sender') == 'jarvis']

            all_text = " ".join([m.get('message', '') for m in user_messages])
            words = all_text.lower().split()

            word_freq = {}
            for word in words:
                word = word.strip('.,!?"')
                if len(word) > 3:
                    word_freq[word] = word_freq.get(word, 0) + 1

            common_topics = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]

            positive_words = ["accha", "badhiya", "shukriya", "dhanyavad", "badiya", "great", "good", "thanks", "thank you"]
            negative_words = ["buray", "galat", "nahi", "problem", "error", "bad", "worst", "hate"]

            positive_count = sum(1 for word in words if word in positive_words)
            negative_count = sum(1 for word in words if word in negative_words)

            if positive_count > negative_count:
                sentiment = "positive"
            elif negative_count > positive_count:
                sentiment = "negative"
            else:
                sentiment = "neutral"

            analysis = f"Total {len(messages)} messages analyzed. User sent {len(user_messages)}, Jarvis responded {len(jarvis_messages)}. Overall sentiment: {sentiment}."

            return {
                "total_messages": len(messages),
                "user_messages": len(user_messages),
                "jarvis_messages": len(jarvis_messages),
                "common_topics": common_topics,
                "sentiment": sentiment,
                "analysis": analysis,
                "session_id": session_id
            }
        except Exception as e:
            logger.error(f"Failed to analyze chat history: {e}", feature="chat_history")
            return {
                "total_messages": 0,
                "user_messages": 0,
                "jarvis_messages": 0,
                "common_topics": [],
                "sentiment": "neutral",
                "analysis": "Analysis failed",
                "session_id": session_id
            }

    def get_learning_from_history(self) -> List[str]:
        """Extract learnings from chat history"""
        try:
            messages = self.load_chat_history()
            learnings = []

            for i in range(len(messages) - 1):
                if messages[i]['sender'] == 'user' and messages[i+1]['sender'] == 'jarvis':
                    user_msg = messages[i]['message'].lower()
                    jarvis_msg = messages[i+1]['message'].lower()

                    if any(word in user_msg for word in ["nahi", "galat", "wrong", "incorrect", "no"]):
                        learnings.append(f"User corrected: {user_msg[:50]} -> Jarvis said: {jarvis_msg[:50]}")

            return learnings[-10:] if len(learnings) > 10 else learnings
        except Exception as e:
            logger.error(f"Failed to get learnings: {e}", feature="chat_history")
            return []

    def export_chat_history(self, session_id: str = None, format: str = "json") -> str:
        """Export chat history to string"""
        try:
            if session_id is None:
                session_id = self.current_session_id

            messages = self.get_session_messages(session_id) if session_id else self.load_chat_history()

            if format == "json":
                return json.dumps(messages, indent=2, ensure_ascii=False)
            elif format == "text":
                lines = []
                for m in messages:
                    sender = "You" if m.get('sender') == 'user' else "Jarvis"
                    timestamp = m.get('timestamp', '')[:16]
                    lines.append(f"[{timestamp}] {sender}: {m.get('message', '')}")
                return "\n".join(lines)
            else:
                return json.dumps(messages, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to export chat history: {e}", feature="chat_history")
            return ""

    def get_history_summary(self) -> Dict[str, Any]:
        """Get summary of all chat history"""
        try:
            history = self.load_chat_history()
            sessions = self.load_chat_sessions()

            return {
                "total_messages": len(history),
                "total_sessions": len(sessions),
                "active_session": self.get_active_session(),
                "recent_sessions": sessions[-5:] if len(sessions) > 5 else sessions,
                "total_user_messages": sum(1 for m in history if m.get('sender') == 'user'),
                "total_jarvis_messages": sum(1 for m in history if m.get('sender') == 'jarvis')
            }
        except Exception as e:
            logger.error(f"Failed to get history summary: {e}", feature="chat_history")
            return {
                "total_messages": 0,
                "total_sessions": 0,
                "active_session": None,
                "recent_sessions": [],
                "total_user_messages": 0,
                "total_jarvis_messages": 0
            }
