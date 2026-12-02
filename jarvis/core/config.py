#!/usr/bin/env python3
"""
Config Manager - Handles settings, persona, and codeword protection.
"""

import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from argon2 import PasswordHasher

logger = logging.getLogger(__name__)


class PersonaConfig:
    """Persona configuration: AI name, address term, voice settings"""
    
    def __init__(self):
        self.ai_name: str = "Jarvis"
        self.address_term: str = "Sir"  # Sir, Madam, Miss
        self.voice_gender: str = "male"  # male, female
        self.voice_language: str = "hi-IN"  # hi-IN, en-IN, en-US
        self.wake_word: str = "jarvis"
        
    def is_configured(self) -> bool:
        return bool(self.ai_name and self.address_term)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'ai_name': self.ai_name,
            'address_term': self.address_term,
            'voice_gender': self.voice_gender,
            'voice_language': self.voice_language,
            'wake_word': self.wake_word,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PersonaConfig':
        p = cls()
        p.ai_name = data.get('ai_name', 'Jarvis')
        p.address_term = data.get('address_term', 'Sir')
        p.voice_gender = data.get('voice_gender', 'male')
        p.voice_language = data.get('voice_language', 'hi-IN')
        p.wake_word = data.get('wake_word', 'jarvis')
        return p


class SettingsConfig:
    """General settings configuration"""
    
    def __init__(self):
        self.memory_folder: str = ""
        self.music_folders: list = []
        self.internet_enabled: bool = False
        self.background_mode: bool = True
        self.auto_listen: bool = True
        self.tts_speed: float = 1.0
        self.tts_pitch: float = 1.0
        self.vad_sensitivity: float = 0.5
        theme: str = "yellow"
        
    def to_dict(self) -> Dict[str, Any]:
        return self.__dict__
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SettingsConfig':
        s = cls()
        for k, v in data.items():
            if hasattr(s, k):
                setattr(s, k, v)
        return s


class CodewordManager:
    """Argon2id-hashed codeword for guide.json edits (set once, immutable)"""
    
    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self.lock_file = config_dir / 'codeword.lock'
        self.ph = PasswordHasher()
        self._is_set = False
        
    def is_set(self) -> bool:
        return self.lock_file.exists()
    
    def set_codeword(self, codeword: str) -> bool:
        """Set codeword (only once)"""
        if self.is_set():
            logger.warning("Codeword already set, cannot change")
            return False
        try:
            hash_val = self.ph.hash(codeword)
            self.lock_file.write_text(hash_val)
            self._is_set = True
            logger.info("Codeword set successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to set codeword: {e}")
            return False
    
    def verify(self, codeword: str) -> bool:
        """Verify codeword"""
        if not self.is_set():
            return False
        try:
            stored_hash = self.lock_file.read_text().strip()
            self.ph.verify(stored_hash, codeword)
            return True
        except Exception:
            return False


class ConfigManager:
    """Main configuration manager"""
    
    def __init__(self, master_folder):
        self.master_folder = master_folder
        self.config_dir = master_folder.config_path
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self.settings_file = self.config_dir / 'settings.json'
        self.persona_file = self.config_dir / 'persona.json'
        self.codeword = CodewordManager(self.config_dir)
        
        self.settings = SettingsConfig()
        self.persona = PersonaConfig()
        
    def load(self) -> bool:
        """Load all configurations"""
        try:
            if self.settings_file.exists():
                data = json.loads(self.settings_file.read_text(encoding='utf-8'))
                self.settings = SettingsConfig.from_dict(data)
            
            if self.persona_file.exists():
                data = json.loads(self.persona_file.read_text(encoding='utf-8'))
                self.persona = PersonaConfig.from_dict(data)
                
            logger.info("Configuration loaded")
            return True
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return False
    
    def save(self) -> bool:
        """Save all configurations"""
        try:
            self.settings_file.write_text(
                json.dumps(self.settings.to_dict(), indent=2, ensure_ascii=False),
                encoding='utf-8'
            )
            self.persona_file.write_text(
                json.dumps(self.persona.to_dict(), indent=2, ensure_ascii=False),
                encoding='utf-8'
            )
            logger.info("Configuration saved")
            return True
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
            return False
    
    def setup_persona(self, ai_name: str, address_term: str, voice_gender: str, 
                      voice_language: str, wake_word: str, codeword: str) -> bool:
        """First-run persona setup with codeword"""
        self.persona.ai_name = ai_name
        self.persona.address_term = address_term
        self.persona.voice_gender = voice_gender
        self.persona.voice_language = voice_language
        self.persona.wake_word = wake_word
        
        if not self.codeword.set_codeword(codeword):
            return False
            
        return self.save()