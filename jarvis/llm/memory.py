#!/usr/bin/env python3
"""Memory Manager - User memory, chat history, learned corrections"""
import json
import logging
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class MemoryManager:
    """Manages user memory, chat history, and learned corrections"""
    
    def __init__(self, master_folder):
        self.master_folder = master_folder
        self.memory_dir = master_folder.memory_path
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        self.user_memory_file = self.memory_dir / 'user_memory.json'
        self.corrections_file = self.memory_dir / 'learned_corrections.json'
        self.chat_db = self.memory_dir / 'chat_history.db'
        
        self.user_memory: Dict = {}
        self.corrections: List = []
        self._init_db()
        self.load()
    
    def _init_db(self):
        """Initialize SQLite chat history DB"""
        try:
            conn = sqlite3.connect(str(self.chat_db))
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_time REAL,
                    end_time REAL,
                    message_count INTEGER,
                    summary TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    role TEXT,
                    content TEXT,
                    timestamp REAL,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                )
            ''')
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"DB init failed: {e}")
    
    def load(self):
        """Load memory and corrections"""
        try:
            if self.user_memory_file.exists():
                self.user_memory = json.loads(self.user_memory_file.read_text(encoding='utf-8'))
            if self.corrections_file.exists():
                self.corrections = json.loads(self.corrections_file.read_text(encoding='utf-8'))
            logger.info("Memory loaded")
        except Exception as e:
            logger.error(f"Failed to load memory: {e}")
    
    def save(self):
        """Save memory and corrections"""
        try:
            self.user_memory_file.write_text(
                json.dumps(self.user_memory, indent=2, ensure_ascii=False),
                encoding='utf-8'
            )
            self.corrections_file.write_text(
                json.dumps(self.corrections, indent=2, ensure_ascii=False),
                encoding='utf-8'
            )
            logger.info("Memory saved")
        except Exception as e:
            logger.error(f"Failed to save memory: {e}")
    
    def set_fact(self, key: str, value: str):
        """Store a personal fact"""
        self.user_memory[key] = value
        self.save()
    
    def get_fact(self, key: str) -> Optional[str]:
        """Retrieve a personal fact"""
        return self.user_memory.get(key)
    
    def get_all_facts(self) -> Dict:
        return self.user_memory.copy()
    
    def learn_correction(self, mistake: str, correction: str):
        """Learn from a mistake (Feature 4)"""
        self.corrections.append({
            'mistake': mistake,
            'correction': correction,
            'timestamp': datetime.now().isoformat()
        })
        # Keep last 100 corrections
        if len(self.corrections) > 100:
            self.corrections = self.corrections[-100:]
        self.save()
        logger.info(f"Learned correction: {mistake[:30]} -> {correction[:30]}")
    
    def get_corrections(self) -> List:
        return self.corrections
    
    def save_session(self, messages: List[Dict]) -> int:
        """Save a chat session to DB"""
        try:
            conn = sqlite3.connect(str(self.chat_db))
            cursor = conn.cursor()
            
            start_time = messages[0].get('timestamp', 0) if messages else 0
            end_time = messages[-1].get('timestamp', 0) if messages else 0
            
            cursor.execute(
                'INSERT INTO sessions (start_time, end_time, message_count) VALUES (?, ?, ?)',
                (start_time, end_time, len(messages))
            )
            session_id = cursor.lastrowid
            
            for msg in messages:
                cursor.execute(
                    'INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)',
                    (session_id, 'user' if msg.get('is_user') else 'assistant',
                     msg.get('text', ''), msg.get('timestamp', 0))
                )
            
            conn.commit()
            conn.close()
            logger.info(f"Session {session_id} saved with {len(messages)} messages")
            return session_id
        except Exception as e:
            logger.error(f"Failed to save session: {e}")
            return -1
    
    def get_sessions(self) -> List[Dict]:
        """Get all chat sessions"""
        try:
            conn = sqlite3.connect(str(self.chat_db))
            cursor = conn.cursor()
            cursor.execute('SELECT id, start_time, end_time, message_count FROM sessions ORDER BY id DESC')
            rows = cursor.fetchall()
            conn.close()
            return [
                {'id': r[0], 'start_time': r[1], 'end_time': r[2], 'message_count': r[3]}
                for r in rows
            ]
        except Exception as e:
            logger.error(f"Failed to get sessions: {e}")
            return []
    
    def get_session_messages(self, session_id: int) -> List[Dict]:
        """Get messages for a specific session"""
        try:
            conn = sqlite3.connect(str(self.chat_db))
            cursor = conn.cursor()
            cursor.execute(
                'SELECT role, content, timestamp FROM messages WHERE session_id = ? ORDER BY id',
                (session_id,)
            )
            rows = cursor.fetchall()
            conn.close()
            return [
                {'role': r[0], 'text': r[1], 'timestamp': r[2], 'is_user': r[0] == 'user'}
                for r in rows
            ]
        except Exception as e:
            logger.error(f"Failed to get session messages: {e}")
            return []