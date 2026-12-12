"""
File Manager Module
Handles file operations for Jarvis
"""

import json
import os
import shutil
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger


class FileManager:
    """Manages file operations for Jarvis"""

    def __init__(self):
        self.data_dir = "data"
        self.chat_history_file = os.path.join(self.data_dir, "chat_history.json")
        self.pending_features_file = os.path.join(self.data_dir, "pending_features.json")
        self.feature_requests_file = os.path.join(self.data_dir, "feature_requests.json")
        self.ai_suggestions_file = os.path.join(self.data_dir, "ai_suggestions.json")
        self.memory_file = os.path.join(self.data_dir, "memory.json")

    def ensure_data_dir(self) -> bool:
        """Ensure data directory exists"""
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            return True
        except Exception as e:
            logger.error(f"Failed to create data directory: {e}", feature="file_manager")
            return False

    def load_json_file(self, file_path: str) -> Dict[str, Any]:
        """Load JSON file"""
        try:
            if not os.path.exists(file_path):
                return {}

            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load {file_path}: {e}", feature="file_manager")
            return {}

    def save_json_file(self, file_path: str, data: Dict[str, Any]) -> bool:
        """Save JSON file"""
        try:
            self.ensure_data_dir()
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save {file_path}: {e}", feature="file_manager")
            return False

    def load_chat_history(self) -> List[Dict[str, Any]]:
        """Load chat history"""
        return self.load_json_file(self.chat_history_file)

    def save_chat_history(self, history: List[Dict[str, Any]]) -> bool:
        """Save chat history"""
        return self.save_json_file(self.chat_history_file, history)

    def load_pending_features(self) -> List[Dict[str, Any]]:
        """Load pending features"""
        return self.load_json_file(self.pending_features_file)

    def save_pending_features(self, features: List[Dict[str, Any]]) -> bool:
        """Save pending features"""
        return self.save_json_file(self.pending_features_file, features)

    def add_pending_feature(self, feature_name: str, problem: str, error: str = "") -> bool:
        """Add feature to pending list"""
        try:
            features = self.load_pending_features()

            features.append({
                "feature": feature_name,
                "problem": problem,
                "error": error,
                "attempts": 1,
                "status": "pending",
                "timestamp": datetime.now().isoformat()
            })

            return self.save_pending_features(features)
        except Exception as e:
            logger.error(f"Failed to add pending feature: {e}", feature="file_manager")
            return False

    def update_pending_feature_attempts(self, feature_name: str) -> bool:
        """Increment attempt count for pending feature"""
        try:
            features = self.load_pending_features()

            for feature in features:
                if feature['feature'] == feature_name and feature['status'] == 'pending':
                    feature['attempts'] += 1
                    break

            return self.save_pending_features(features)
        except Exception as e:
            logger.error(f"Failed to update pending feature: {e}", feature="file_manager")
            return False

    def load_feature_requests(self) -> List[Dict[str, Any]]:
        """Load feature requests"""
        return self.load_json_file(self.feature_requests_file)

    def save_feature_requests(self, requests: List[Dict[str, Any]]) -> bool:
        """Save feature requests"""
        return self.save_json_file(self.feature_requests_file, requests)

    def add_feature_request(self, request_text: str, category: str = "jarvis") -> bool:
        """Add new feature request"""
        try:
            requests = self.load_feature_requests()

            requests.append({
                "request": request_text,
                "category": category,
                "status": "pending",
                "timestamp": datetime.now().isoformat()
            })

            return self.save_feature_requests(requests)
        except Exception as e:
            logger.error(f"Failed to add feature request: {e}", feature="file_manager")
            return False

    def load_ai_suggestions(self) -> List[Dict[str, Any]]:
        """Load AI suggestions"""
        return self.load_json_file(self.ai_suggestions_file)

    def save_ai_suggestions(self, suggestions: List[Dict[str, Any]]) -> bool:
        """Save AI suggestions"""
        return self.save_json_file(self.ai_suggestions_file, suggestions)

    def add_ai_suggestion(self, ai_name: str, suggestion: str, step: int = 0, completed: bool = False) -> bool:
        """Add AI suggestion"""
        try:
            suggestions = self.load_ai_suggestions()

            # Keep only one active suggestion
            if not completed:
                suggestions = [s for s in suggestions if not s.get('completed', False)]

            suggestions.append({
                "ai_name": ai_name,
                "suggestion": suggestion,
                "step": step,
                "completed": completed,
                "timestamp": datetime.now().isoformat()
            })

            # Keep only 5 suggestions
            if len(suggestions) > 5:
                suggestions = suggestions[-5:]

            return self.save_ai_suggestions(suggestions)
        except Exception as e:
            logger.error(f"Failed to add AI suggestion: {e}", feature="file_manager")
            return False

    def clear_ai_suggestions(self) -> bool:
        """Clear all AI suggestions"""
        try:
            return self.save_ai_suggestions([])
        except Exception as e:
            logger.error(f"Failed to clear AI suggestions: {e}", feature="file_manager")
            return False

    def load_memory(self) -> Dict[str, Any]:
        """Load memory file"""
        return self.load_json_file(self.memory_file)

    def save_memory(self, memory: Dict[str, Any]) -> bool:
        """Save memory file"""
        return self.save_json_file(self.memory_file, memory)

    def add_to_memory(self, entry: str, type: str = "general") -> bool:
        """Add entry to memory"""
        try:
            memory = self.load_memory()

            if "entries" not in memory:
                memory["entries"] = []

            memory["entries"].append({
                "entry": entry,
                "type": type,
                "timestamp": datetime.now().isoformat()
            })

            # Keep only last 100 entries
            if len(memory["entries"]) > 100:
                memory["entries"] = memory["entries"][-100:]

            return self.save_memory(memory)
        except Exception as e:
            logger.error(f"Failed to add to memory: {e}", feature="file_manager")
            return False

    def clear_memory(self) -> bool:
        """Clear memory file"""
        try:
            return self.save_memory({"entries": []})
        except Exception as e:
            logger.error(f"Failed to clear memory: {e}", feature="file_manager")
            return False

    def get_memory_summary(self) -> Dict[str, Any]:
        """Get memory summary"""
        try:
            memory = self.load_memory()
            entries = memory.get("entries", [])

            type_counts = {}
            for entry in entries:
                entry_type = entry.get("type", "general")
                if entry_type not in type_counts:
                    type_counts[entry_type] = 0
                type_counts[entry_type] += 1

            return {
                "total_entries": len(entries),
                "type_counts": type_counts,
                "recent_entries": entries[-10:] if len(entries) > 10 else entries
            }
        except Exception as e:
            logger.error(f"Failed to get memory summary: {e}", feature="file_manager")
            return {"total_entries": 0, "type_counts": {}, "recent_entries": []}

    def backup_data(self, backup_path: str) -> bool:
        """Backup all data files"""
        try:
            self.ensure_data_dir()

            if os.path.exists(backup_path):
                shutil.rmtree(backup_path)

            shutil.copytree(self.data_dir, backup_path)
            return True
        except Exception as e:
            logger.error(f"Failed to backup data: {e}", feature="file_manager")
            return False

    def restore_data(self, backup_path: str) -> bool:
        """Restore data from backup"""
        try:
            if not os.path.exists(backup_path):
                return False

            self.ensure_data_dir()

            # Clear current data
            for item in os.listdir(self.data_dir):
                item_path = os.path.join(self.data_dir, item)
                if os.path.isfile(item_path):
                    os.remove(item_path)
                elif os.path.isdir(item_path):
                    shutil.rmtree(item_path)

            # Restore from backup
            shutil.copytree(backup_path, self.data_dir)
            return True
        except Exception as e:
            logger.error(f"Failed to restore data: {e}", feature="file_manager")
            return False


# Global file manager instance
file_manager = FileManager()