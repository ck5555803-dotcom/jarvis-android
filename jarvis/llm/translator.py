#!/usr/bin/env python3
"""Offline Translator - Hindi <-> English"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class OfflineTranslator:
    """Hindi-English offline translation"""
    
    def __init__(self):
        self.translator = None
        self._init_translator()
    
    def _init_translator(self):
        """Initialize Argos Translate or MarianMT"""
        try:
            # Try Argos Translate first
            import argostranslate.package
            import argostranslate.translate
            self.translator = 'argos'
            logger.info("Argos Translate initialized")
        except ImportError:
            logger.warning("Argos Translate not available")
            self.translator = None
    
    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text between languages"""
        if not text:
            return text
        
        # Language codes: 'hi' (Hindi), 'en' (English)
        if source_lang == target_lang:
            return text
        
        try:
            if self.translator == 'argos':
                import argostranslate.translate
                return argostranslate.translate.translate(text, source_lang, target_lang)
        except Exception as e:
            logger.error(f"Translation failed: {e}")
        
        # Fallback: simple dictionary-based for common phrases
        return self._dictionary_translate(text, source_lang, target_lang)
    
    def _dictionary_translate(self, text: str, src: str, tgt: str) -> str:
        """Simple dictionary-based translation fallback"""
        # Basic Hindi-English dictionary
        hi_en = {
            'paani': 'water', 'khana': 'food', 'ghar': 'home',
            'madad': 'help', 'doctor': 'doctor', 'hospital': 'hospital',
            'police': 'police', 'fire': 'fire', 'emergency': 'emergency',
            'hello': 'namaste', 'thank you': 'dhanyavaad', 'yes': 'haan',
            'no': 'nahi', 'please': 'kripya', 'sorry': 'maaf kijiye',
        }
        
        if src == 'hi' and tgt == 'en':
            words = text.lower().split()
            translated = [hi_en.get(w, w) for w in words]
            return ' '.join(translated)
        elif src == 'en' and tgt == 'hi':
            en_hi = {v: k for k, v in hi_en.items()}
            words = text.lower().split()
            translated = [en_hi.get(w, w) for w in words]
            return ' '.join(translated)
        
        return text
    
    def detect_and_translate(self, text: str, target_lang: str = 'hi') -> str:
        """Auto-detect language and translate to target"""
        from jarvis.llm.prompt import LanguageDetector
        detected = LanguageDetector.detect(text)
        
        if detected == 'hindi' and target_lang == 'en':
            return self.translate(text, 'hi', 'en')
        elif detected == 'english' and target_lang == 'hi':
            return self.translate(text, 'en', 'hi')
        elif detected == 'hinglish':
            # Hinglish -> Hindi (per spec)
            if target_lang == 'hi':
                return text  # Already has Hindi
            else:
                return self.translate(text, 'hi', 'en')
        
        return text