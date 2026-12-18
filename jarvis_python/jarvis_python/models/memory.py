"""
Memory Manager Module

Handles Jarvis memory and learning from mistakes.
Part of the core system - remembers errors, learnings, and user interactions.
"""

import os
import json
from datetime import datetime
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class MemoryManager:
    """Manages Jarvis memory and learning"""
    
    def __init__(self):
        self.memory_file = "data/memory.json"
        self.generation_file = "data/generation.json"
    
    def initialize_memory(self):
        """Initialize memory file"""
        try:
            memory = {
                "entries": [],
                "mistakes": [],
                "learnings": [],
                "last_updated": datetime.now().isoformat()
            }
            return file_manager.save_json_file(self.memory_file, memory)
        except Exception as e:
            logger_error(f"Failed to initialize memory: {e}", "memory")
            return False
    
    def add_entry(self, entry: str, type: str = "general") -> bool:
        """Add entry to memory"""
        try:
            memory = file_manager.load_json_file(self.memory_file)
            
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
            
            memory["last_updated"] = datetime.now().isoformat()
            
            return file_manager.save_json_file(self.memory_file, memory)
        except Exception as e:
            logger_error(f"Failed to add memory entry: {e}", "memory")
            return False
    
    def record_mistake(self, mistake: str, correction: str = "") -> bool:
        """Record a mistake for learning"""
        try:
            memory = file_manager.load_json_file(self.memory_file)
            
            if "mistakes" not in memory:
                memory["mistakes"] = []
            
            memory["mistakes"].append({
                "mistake": mistake,
                "correction": correction,
                "timestamp": datetime.now().isoformat()
            })
            
            # Keep only last 50 mistakes
            if len(memory["mistakes"]) > 50:
                memory["mistakes"] = memory["mistakes"][-50:]
            
            memory["last_updated"] = datetime.now().isoformat()
            
            return file_manager.save_json_file(self.memory_file, memory)
        except Exception as e:
            logger_error(f"Failed to record mistake: {e}", "memory")
            return False
    
    def record_learning(self, learning: str) -> bool:
        """Record a learning from mistakes"""
        try:
            memory = file_manager.load_json_file(self.memory_file)
            
            if "learnings" not in memory:
                memory["learnings"] = []
            
            memory["learnings"].append({
                "learning": learning,
                "timestamp": datetime.now().isoformat()
            })
            
            # Keep only last 30 learnings
            if len(memory["learnings"]) > 30:
                memory["learnings"] = memory["learnings"][-30:]
            
            memory["last_updated"] = datetime.now().isoformat()
            
            return file_manager.save_json_file(self.memory_file, memory)
        except Exception as e:
            logger_error(f"Failed to record learning: {e}", "memory")
            return False
    
    def get_memory_summary(self) -> Dict[str, Any]:
        """Get memory summary"""
        try:
            memory = file_manager.load_json_file(self.memory_file)
            
            type_counts = {}
            for entry in memory.get("entries", []):
                entry_type = entry.get("type", "general")
                if entry_type not in type_counts:
                    type_counts[entry_type] = 0
                type_counts[entry_type] += 1
            
            return {
                "total_entries": len(memory.get("entries", [])),
                "total_mistakes": len(memory.get("mistakes", [])),
                "total_learnings": len(memory.get("learnings", [])),
                "type_counts": type_counts,
                "recent_entries": memory.get("entries", [])[-10:] if len(memory.get("entries", [])) > 10 else memory.get("entries", []),
                "recent_mistakes": memory.get("mistakes", [])[-5:] if len(memory.get("mistakes", [])) > 5 else memory.get("mistakes", []),
                "recent_learnings": memory.get("learnings", [])[-5:] if len(memory.get("learnings", [])) > 5 else memory.get("learnings", [])
            }
        except Exception as e:
            logger_error(f"Failed to get memory summary: {e}", "memory")
            return {
                "total_entries": 0,
                "total_mistakes": 0,
                "total_learnings": 0,
                "type_counts": {},
                "recent_entries": [],
                "recent_mistakes": [],
                "recent_learnings": []
            }
    
    def get_mistake_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent mistake history"""
        try:
            memory = file_manager.load_json_file(self.memory_file)
            return memory.get("mistakes", [])[-limit:]
        except Exception as e:
            logger_error(f"Failed to get mistake history: {e}", "memory")
            return []
    
    def get_learning_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent learning history"""
        try:
            memory = file_manager.load_json_file(self.memory_file)
            return memory.get("learnings", [])[-limit:]
        except Exception as e:
            logger_error(f"Failed to get learning history: {e}", "memory")
            return []
    
    def clear_memory(self) -> bool:
        """Clear all memory data"""
        try:
            return self.initialize_memory()
        except Exception as e:
            logger_error(f"Failed to clear memory: {e}", "memory")
            return False
    
    def daily_review(self) -> str:
        """Perform daily review and generate summary"""
        try:
            memory = file_manager.load_json_file(self.memory_file)
            
            mistakes = memory.get("mistakes", [])
            learnings = memory.get("learnings", [])
            
            review_points = []
            
            if mistakes:
                review_points.append(f"Maine aaj {len(mistakes)} galti ki. Aaj seekha: {', '.join([m['mistake'][-30:] if len(m['mistake']) > 30 else m['mistake'] for m in mistakes[-3:]])}")
            
            if learnings:
                review_points.append(f"Maine {len(learnings)} naya seekha. {', '.join(l['learning'][-50:] if len(l['learning']) > 50 else l['learning'] for l in learnings[-3:])}")
            
            review_points.append("Aaj kaam sahi kiya. Aage se dobara galti nahi hogi.")
            
            return " | ".join(review_points)
        except Exception as e:
            logger_error(f"Failed to perform daily review: {e}", "memory")
            return "Aaj kaam sahi kiya. Aage se dobara galti nahi hogi."


# Global memory manager instance
memory_manager = MemoryManager()