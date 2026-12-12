"""
Guard File Code-Word Lock Module (Feature 49/50)
Guide file (guide.json) is locked with a code word.
Code word is set ONCE (set-once). Edits to guide.json require code word.
Provides UI access path to read guide.json.
"""

import os
import json
import hashlib
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from utils.file_manager import file_manager
from config.settings import settings


class GuideLock:
    """Manages code-word lock for the guard file (guide.json)"""

    def __init__(self):
        self.guard_file = "guides.json"
        self.lock_file = "data/guide_lock.json"
        self.code_word_set = False
        self.code_word_hash = ""
        self._load_lock_state()

    def _load_lock_state(self) -> None:
        """Load lock state from file"""
        try:
            lock_data = file_manager.load_json_file(self.lock_file)
            self.code_word_set = lock_data.get("code_word_set", False)
            self.code_word_hash = lock_data.get("code_word_hash", "")
        except Exception as e:
            logger.error(f"Failed to load lock state: {e}", feature="guide_lock")

    def _save_lock_state(self) -> bool:
        """Save lock state to file"""
        try:
            lock_data = {
                "code_word_set": self.code_word_set,
                "code_word_hash": self.code_word_hash,
                "set_at": datetime.now().isoformat()
            }
            return file_manager.save_json_file(self.lock_file, lock_data)
        except Exception as e:
            logger.error(f"Failed to save lock state: {e}", feature="guide_lock")
            return False

    @staticmethod
    def _hash_code_word(code_word: str) -> str:
        """Hash a code word for storage"""
        return hashlib.sha256(code_word.encode("utf-8")).hexdigest()

    def is_code_word_set(self) -> bool:
        """Check if code word has been set"""
        return self.code_word_set

    def set_code_word(self, code_word: str) -> Dict[str, Any]:
        """Set the code word (set-once: only if not already set)"""
        try:
            if self.code_word_set:
                return {
                    "success": False,
                    "message": "Code word pehle se set hai. Ek baar set hone ke baad badla nahi ja sakta."
                }

            if not code_word or len(code_word) < 4:
                return {
                    "success": False,
                    "message": "Code word kam se kam 4 characters ka hona chahiye."
                }

            self.code_word_hash = self._hash_code_word(code_word)
            self.code_word_set = True
            saved = self._save_lock_state()

            if saved:
                # Also store in settings for cross-module access
                settings.set("guide_code_word", code_word)
                settings.set("guide_code_word_set", True)

            return {
                "success": saved,
                "message": "Code word set ho gaya. Ab guide file lock hai. Isse edit karne ke liye code word chahiye."
            }
        except Exception as e:
            logger.error(f"Failed to set code word: {e}", feature="guide_lock")
            return {
                "success": False,
                "error": str(e),
                "message": "Code word set karne me error aaya."
            }

    def verify_code_word(self, code_word: str) -> bool:
        """Verify a code word against the stored hash"""
        try:
            if not self.code_word_set:
                return False
            return self._hash_code_word(code_word) == self.code_word_hash
        except Exception as e:
            logger.error(f"Failed to verify code word: {e}", feature="guide_lock")
            return False

    def unlock_guide(self, code_word: str) -> Dict[str, Any]:
        """Unlock guide file access with code word"""
        try:
            if not self.verify_code_word(code_word):
                return {
                    "success": False,
                    "message": "Galat code word. Guide file access nahi diya ja sakta."
                }

            if not os.path.exists(self.guard_file):
                return {
                    "success": False,
                    "message": "Guide file nahi mili."
                }

            with open(self.guard_file, "r", encoding="utf-8") as f:
                guide_data = json.load(f)

            return {
                "success": True,
                "message": "Guide file unlock ho gayi.",
                "guide": guide_data
            }
        except Exception as e:
            logger.error(f"Failed to unlock guide: {e}", feature="guide_lock")
            return {
                "success": False,
                "error": str(e),
                "message": "Guide file kholne me error aaya."
            }

    def edit_guide(self, code_word: str, new_content: Dict[str, Any]) -> Dict[str, Any]:
        """Edit guide file (requires valid code word)"""
        try:
            if not self.verify_code_word(code_word):
                return {
                    "success": False,
                    "message": "Galat code word. Guide file edit karne ki permission nahi hai."
                }

            if not self.code_word_set:
                return {
                    "success": False,
                    "message": "Code word set nahi hai. Pehle code word set karein."
                }

            # Write new content to guard file
            with open(self.guard_file, "w", encoding="utf-8") as f:
                json.dump(new_content, f, indent=2, ensure_ascii=False)

            logger.info("Guide file edited successfully", feature="guide_lock")

            return {
                "success": True,
                "message": "Guide file update ho gayi."
            }
        except Exception as e:
            logger.error(f"Failed to edit guide: {e}", feature="guide_lock")
            return {
                "success": False,
                "error": str(e),
                "message": "Guide file update karne me error aaya."
            }

    def get_guide_read_only(self) -> Dict[str, Any]:
        """Read guide file without code word (read-only access)"""
        try:
            if not os.path.exists(self.guard_file):
                return {
                    "success": False,
                    "message": "Guide file nahi mili."
                }

            with open(self.guard_file, "r", encoding="utf-8") as f:
                guide_data = json.load(f)

            return {
                "success": True,
                "message": "Guide file read-only access.",
                "guide": guide_data,
                "read_only": True
            }
        except Exception as e:
            logger.error(f"Failed to read guide: {e}", feature="guide_lock")
            return {
                "success": False,
                "error": str(e),
                "message": "Guide file padhne me error aaya."
            }

    def get_lock_status(self) -> Dict[str, Any]:
        """Get current lock status"""
        return {
            "code_word_set": self.code_word_set,
            "guard_file": self.guard_file,
            "locked": self.code_word_set,
            "can_edit": self.code_word_set,
            "can_read": True
        }


# Global guide lock instance
guide_lock = GuideLock()
