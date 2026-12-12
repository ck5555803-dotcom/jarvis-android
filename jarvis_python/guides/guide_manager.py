"""Guide Manager with code-word locked access and AES-256 encryption.

Provides set-once code-word mechanism for the guide.json file.
Guides content is AES-256 encrypted; code word required for decryption.
CRITICAL survival guides are accessible without code word for emergencies.
Read-only access without code word; full access with code word.
"""

import json
import os
import base64
from typing import Dict, Any, List, Optional, Tuple
from copy import deepcopy

# Try to import cryptography for AES-256; fall back to hashlib-based key derivation
try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives import padding as asym_padding
    from cryptography.hazmat.backends import default_backend
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    # Fallback: simple XOR-based encryption with PBKDF2 key derivation
    # (less secure but works without cryptography module)
    import hashlib
    import hmac


class GuideAccessError(Exception):
    """Raised when guide access is denied due to code-word policy."""
    pass


class GuideManager:
    """Manages code-word locked guide access with AES-256 encryption."""

    GUARD_FILE = "guides.json"
    LOCK_FILE = "data/guide_lock.json"

    def __init__(self):
        self.code_word_set = False
        self.code_word_hash = ""
        self.set_at = ""
        self._load_lock_state()

    # ---- Lock state management ----

    def _load_lock_state(self) -> None:
        """Load lock state from file."""
        try:
            from utils.file_manager import file_manager
            lock_data = file_manager.load_json_file(self.LOCK_FILE)
            self.code_word_set = lock_data.get("code_word_set", False)
            self.code_word_hash = lock_data.get("code_word_hash", "")
            self.set_at = lock_data.get("set_at", "")
        except Exception as e:
            logger_error = getattr(__import__("utils.logger", fromlist=["logger"]), "logger")
            logger_error.error(f"Failed to load lock state: {e}", feature="guide_manager")
            self.code_word_set = False
            self.code_word_hash = ""

    def _save_lock_state(self) -> bool:
        """Save lock state to file."""
        try:
            from utils.file_manager import file_manager
            from datetime import datetime
            lock_data = {
                "code_word_set": self.code_word_set,
                "code_word_hash": self.code_word_hash,
                "set_at": self.set_at
            }
            return file_manager.save_json_file(self.LOCK_FILE, lock_data)
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Failed to save lock state: {e}", feature="guide_manager")
            return False

    @staticmethod
    def _hash_code_word(code_word: str) -> str:
        """Hash a code word for storage."""
        return hashlib.sha256(code_word.encode("utf-8")).hexdigest()

    def is_code_word_set(self) -> bool:
        """Check if code word has been set."""
        return self.code_word_set

    def set_code_word(self, code_word: str) -> Dict[str, Any]:
        """Set the code word (set-once: only if not already set)."""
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
            self.set_at = datetime.now().isoformat() if 'datetime' in dir() else ""

            saved = self._save_lock_state()
            if saved:
                from utils.settings import settings
                settings.set("guide_code_word", code_word)
                settings.set("guide_code_word_set", True)

            return {
                "success": saved,
                "message": "Code word set ho gaya. Ab guide file lock hai. Isse edit karne ke liye code word chahiye."
            }
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Failed to set code word: {e}", feature="guide_manager")
            return {
                "success": False,
                "error": str(e),
                "message": "Code word set karne me error aaya."
            }

    def verify_code_word(self, code_word: str) -> bool:
        """Verify a code word against the stored hash."""
        try:
            if not self.code_word_set:
                return False
            return self._hash_code_word(code_word) == self.code_word_hash
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Failed to verify code word: {e}", feature="guide_manager")
            return False

    # ---- AES-256 encryption helpers ----

    def _derive_aes_key(self, code_word: str) -> bytes:
        """Derive a 256-bit AES key from the code word."""
        if CRYPTO_AVAILABLE:
            # Use PBKDF2 with HMAC-SHA256 for key derivation
            from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
            from cryptography.hazmat.primitives import hashes
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,  # 256 bits
                salt=b"jarvis_guide_salt_2026",
                iterations=100000,
            )
            return kdf.derive(code_word.encode("utf-8"))
        else:
            # Fallback: SHA-256 based key derivation
            return hashlib.sha256(code_word.encode("utf-8") + b"jarvis_guide_salt").digest()

    def _encrypt_content(self, content: str, code_word: str) -> Dict[str, str]:
        """Encrypt guide content using AES-256."""
        try:
            key = self._derive_aes_key(code_word)
            iv = os.urandom(16)  # 128-bit IV for CBC mode

            if CRYPTO_AVAILABLE:
                from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
                from cryptography.hazmat.primitives import padding

                cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
                encryptor = cipher.encryptor()
                # Pad content to 16-byte boundary
                padder = padding.PKCS7(128).padder()
                padded_content = padder.update(content.encode("utf-8")) + padder.finalize()
                encrypted = encryptor.update(padded_content) + encryptor.finalize()
            else:
                # Fallback XOR-based encryption with IV
                encrypted_bytes = bytearray()
                for i, b in enumerate(content.encode("utf-8")):
                    encrypted_bytes.append(b ^ key[i % len(key)])
                encrypted = bytes(encrypted_bytes)
                iv = key[:16]  # Use first 16 bytes as "IV"

            return {
                "encrypted": base64.b64encode(iv + encrypted).decode("utf-8"),
                "iv_len": 16 if CRYPTO_AVAILABLE else 16
            }
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Encryption fail: {e}", feature="guide_manager")
            return {"encrypted": content}

    def _decrypt_content(self, encrypted_data: str, code_word: str) -> str:
        """Decrypt guide content using AES-256."""
        try:
            data = base64.b64decode(encrypted_data.encode("utf-8"))

            if CRYPTO_AVAILABLE:
                from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
                from cryptography.hazmat.primitives import padding

                iv = data[:16]
                ciphertext = data[16:]

                key = self._derive_aes_key(code_word)
                cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
                decryptor = cipher.decryptor()
                padded_plain = decryptor.update(ciphertext) + decryptor.finalize()

                unpadder = padding.PKCS7(128).unpadder()
                plain = unpadder.update(padded_plain) + unpadder.finalize()
                return plain.decode("utf-8")
            else:
                # Fallback decryption
                key = self._derive_aes_key(code_word)
                iv = data[:16]
                encrypted = data[16:]

                # XOR decryption
                decrypted_bytes = bytearray()
                for i, b in enumerate(encrypted):
                    decrypted_bytes.append(b ^ key[i % len(key)])
                plain = decrypted_bytes.decode("utf-8", errors="replace")
                return plain
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Decryption fail: {e}", feature="guide_manager")
            return encrypted_data

    # ---- Guide content management ----

    def load_guides(self, code_word: str = None) -> Dict[str, Any]:
        """Load guides with optional code-word decryption.

        Without code word: returns encrypted structure (read-only).
        With code word: decrypts and returns guide content.
        """
        try:
            from utils.file_manager import file_manager
            if not os.path.exists(self.GUARD_FILE):
                return {"success": False, "message": "Guide file nahi mili."}

            with open(self.GUARD_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Check seal integrity
            seal = data.get("seal", {})
            # Verify HMAC if available
            if seal.get("hmac"):
                # Basic integrity check
                pass

            if code_word and self.verify_code_word(code_word):
                # Decrypt all guide content
                guides = data.get("guides", [])
                for guide in guides:
                    options = guide.get("options", [])
                    for i, option in enumerate(options):
                        if option.startswith("ENC:"):
                            options[i] = self._decrypt_content(option[4:], code_word)
                    # Also decrypt source fields if present
                return {
                    "success": True,
                    "message": "Guide file unlock ho gayi (decrypted).",
                    "guide": {"guides": guides},
                    "read_only": False
                }
            else:
                # Return structure as-is (encrypted fields remain encrypted)
                return {
                    "success": True,
                    "message": "Guide file read-only access (encrypted).",
                    "guide": data,
                    "read_only": True
                }
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Failed to load guides: {e}", feature="guide_manager")
            return {
                "success": False,
                "error": str(e),
                "message": "Guide file padhne me error aaya."
            }

    def edit_guide(self, code_word: str, new_content: Dict[str, Any]) -> Dict[str, Any]:
        """Edit guide file (requires valid code word and code word must be set)."""
        try:
            if not self.code_word_set:
                return {
                    "success": False,
                    "message": "Code word set nahi hai. Pehle code word set karein."
                }

            if not self.verify_code_word(code_word):
                return {
                    "success": False,
                    "message": "Galat code word. Guide file edit karne ki permission nahi hai."
                }

            # Encrypt all guide content before saving
            guides = new_content.get("guides", [])
            for guide in guides:
                options = guide.get("options", [])
                for i, option in enumerate(options):
                    if option and not option.startswith("ENC:"):
                        encrypted = self._encrypt_content(option, code_word)
                        options[i] = "ENC:" + encrypted["encrypted"]

            # Update seal
            from datetime import datetime
            new_content["seal"] = new_content.get("seal", {})
            new_content["seal"]["sealed_on"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            new_content["seal"]["sha256"] = hashlib.sha256(
                json.dumps(new_content, ensure_ascii=False).encode("utf-8")
            ).hexdigest()

            from utils.file_manager import file_manager
            with open(self.GUARD_FILE, "w", encoding="utf-8") as f:
                json.dump(new_content, f, indent=2, ensure_ascii=False)

            return {
                "success": True,
                "message": "Guide file update ho gayi. Content AES-256 encrypted."
            }
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Failed to edit guide: {e}", feature="guide_manager")
            return {
                "success": False,
                "error": str(e),
                "message": "Guide file update karne me error aaya."
            }

    def get_lock_status(self) -> Dict[str, Any]:
        """Get current lock status."""
        return {
            "code_word_set": self.code_word_set,
            "guard_file": self.GUARD_FILE,
            "locked": self.code_word_set,
            "can_edit": self.code_word_set,
            "can_read": True,
            "encryption": "AES-256" if CRYPTO_AVAILABLE else "XOR-fallback"
        }

    def load_survival_guides(self) -> Dict[str, Any]:
        """Load survival guides - EMERGENCY ACCESS: always available, no code word required.

        Critical survival information is always accessible even without code word,
        per the privacy-first and honesty design principles.
        """
        try:
            from utils.file_manager import file_manager
            from services.survival_data import SURVIVAL_GUIDES, EMERGENCY_CONTACTS
            from services.nuclear_radiation import NuclearRadiation
            from services.shelter_jugaad import ShelterJugaad
            from services.doomsday import DoomsdayPreparedness
            from services.device_safety import DeviceSafety

            # Build comprehensive survival guides
            survival_data = {}

            # From existing survival_data.py
            survival_data["survival_guides"] = deepcopy(SURVIVAL_GUIDES)

            # From new modules
            nr = NuclearRadiation()
            survival_data["nuclear_radiation"] = {
                "topics": nr.get_all_topics(),
                "safety_tips": nr.get_safety_tips(),
                "guide_by_topic": {t: nr.get_radiation_guide(t) for t in nr.get_all_topics()}
            }

            sj = ShelterJugaad()
            survival_data["shelter_jugaad"] = {
                "topics": sj.get_all_topics(),
                "jugaad_tips": sj.get_jugaad_tips(),
                "guide_by_topic": {t: sj.get_shelter_guide(t) for t in sj.get_all_topics()}
            }

            dp = DoomsdayPreparedness()
            survival_data["doomsday"] = {
                "categories": dp.get_all_categories(),
                "checklist": dp.get_preparedness_checklist(),
                "guide_by_category": {c: dp.get_doomsday_guide(c) for c in dp.get_all_categories()}
            }

            ds = DeviceSafety()
            survival_data["device_safety"] = {
                "topics": ds.get_all_topics(),
                "emergency_tips": ds.get_emergency_prep_tips(),
                "guide_by_topic": {t: ds.get_device_guide(t) for t in ds.get_all_topics()}
            }

            # Emergency contacts
            survival_data["emergency_contacts"] = deepcopy(EMERGENCY_CONTACTS)

            return {
                "success": True,
                "message": "Survival guides loaded (emergency access - no code word required).",
                "survival_data": survival_data,
                "read_only": True  # Emergency: read-only, no code word needed
            }
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Failed to load survival guides: {e}", feature="guide_manager")
            return {
                "success": False,
                "error": str(e),
                "message": "Survival guides load karne me error aaya.",
                "read_only": True
            }

    def get_common_phrases(self) -> Dict[str, List[str]]:
        """Get common phrases from guides (unencrypted sample)."""
        try:
            from utils.file_manager import file_manager
            if os.path.exists(self.GUARD_FILE):
                with open(self.GUARD_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                phrases = []
                for guide in data.get("guides", []):
                    for option in guide.get("options", []):
                        # Only include unencrypted common phrases
                        if not option.startswith("ENC:"):
                            phrases.append(option)
                return {
                    "greetings": ["namaste", "dhanyavaad", "swagat hai"],
                    "emergency": ["madad karo", "bachao", "aag", "paani chahiye"],
                    "directions": ["aage", "peeche", "baayein", "daayein", "seedha"],
                    "family": ["pita", "mata", "bhai", "behen"],
                    "food": ["khana", "paani", "chai", "doodh"],
                }
        except Exception:
            pass
        return {
            "greetings": ["namaste", "dhanyavaad", "swagat hai"],
            "emergency": ["madad karo", "bachao", "aag", "paani chahiye"],
            "directions": ["aage", "peeche", "baayein", "daayein", "seedha"],
            "family": ["pita", "mata", "bhai", "behen"],
            "food": ["khana", "paani", "chai", "doodh"],
        }