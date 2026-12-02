#!/usr/bin/env python3
"""Chat History Analyzer - Extract patterns from chat history"""
import logging
import json
from typing import List, Dict
from collections import Counter
from datetime import datetime

logger = logging.getLogger(__name__)


class ChatAnalyzer:
    """Analyze chat history for personalization"""
    
    def __init__(self, memory_manager):
        self.memory_manager = memory_manager
    
    def analyze_session(self, messages: List[Dict]) -> Dict:
        """Analyze a single chat session"""
        if not messages:
            return {}
        
        user_msgs = [m for m in messages if m.get('is_user')]
        assistant_msgs = [m for m in messages if not m.get('is_user')]
        
        # Extract topics (simple keyword extraction)
        all_text = ' '.join(m.get('text', '') for m in messages).lower()
        words = all_text.split()
        word_freq = Counter(words)
        top_words = [w for w, c in word_freq.most_common(10) if len(w) > 3]
        
        # Time analysis
        timestamps = [m.get('timestamp', 0) for m in messages if m.get('timestamp')]
        duration = (max(timestamps) - min(timestamps)) if len(timestamps) > 1 else 0
        
        return {
            'message_count': len(messages),
            'user_messages': len(user_msgs),
            'assistant_messages': len(assistant_msgs),
            'top_topics': top_words,
            'duration_seconds': duration,
            'avg_message_length': sum(len(m.get('text', '')) for m in messages) / len(messages) if messages else 0
        }
    
    def extract_preferences(self, sessions: List[Dict]) -> Dict:
        """Extract user preferences from multiple sessions"""
        preferences = {
            'frequent_topics': [],
            'preferred_language': 'hindi',
            'active_hours': [],
            'common_commands': []
        }
        
        all_messages = []
        for session in sessions:
            all_messages.extend(session.get('messages', []))
        
        if not all_messages:
            return preferences
        
        # Language preference
        hindi_count = sum(1 for m in all_messages if any('\u0900' <= c <= '\u097F' for c in m.get('text', '')))
        total = len(all_messages)
        if hindi_count / max(total, 1) > 0.5:
            preferences['preferred_language'] = 'hindi'
        else:
            preferences['preferred_language'] = 'english'
        
        # Frequent topics
        all_text = ' '.join(m.get('text', '') for m in all_messages).lower()
        words = [w for w in all_text.split() if len(w) > 4]
        word_freq = Counter(words)
        preferences['frequent_topics'] = [w for w, c in word_freq.most_common(5)]
        
        # Common commands (first words of user messages)
        user_msgs = [m.get('text', '') for m in all_messages if m.get('is_user')]
        first_words = [m.split()[0].lower() for m in user_msgs if m.split()]
        cmd_freq = Counter(first_words)
        preferences['common_commands'] = [w for w, c in cmd_freq.most_common(5)]
        
        return preferences
    
    def generate_summary(self, sessions: List[Dict]) -> str:
        """Generate a summary of chat history"""
        if not sessions:
            return "No chat history to analyze."
        
        prefs = self.extract_preferences(sessions)
        total_msgs = sum(len(s.get('messages', [])) for s in sessions)
        
        summary = f"Chat History Summary:\n"
        summary += f"- Total sessions: {len(sessions)}\n"
        summary += f"- Total messages: {total_msgs}\n"
        summary += f"- Preferred language: {prefs['preferred_language']}\n"
        summary += f"- Frequent topics: {', '.join(prefs['frequent_topics'])}\n"
        summary += f"- Common commands: {', '.join(prefs['common_commands'])}\n"
        
        return summary