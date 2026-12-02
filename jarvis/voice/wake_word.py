#!/usr/bin/env python3
"""Wake Word Detection - Vosk-based custom keyword spotting"""
import logging
import json
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class WakeWordDetector:
    """Detects 'Jarvis' wake word using Vosk partial results"""
    
    def __init__(self, wake_word: str = "jarvis", model_path: str = ""):
        self.wake_word = wake_word.lower()
        self.model_path = model_path
        self.is_active = False
        self._on_wake = None
        self._vosk_model = None
        self._recognizer = None
        
    def initialize(self) -> bool:
        """Initialize wake word detector"""
        try:
            if self.model_path and __import__('os').path.exists(self.model_path):
                from vosk import Model, KaldiRecognizer
                self._vosk_model = Model(self.model_path)
                self._recognizer = KaldiRecognizer(self._vosk_model, 16000)
                logger.info(f"Wake word detector initialized with Vosk: {self.wake_word}")
                return True
            else:
                logger.warning("Vosk model not found, using simple threshold detection")
                return True
        except Exception as e:
            logger.error(f"Wake word init failed: {e}")
            return False
    
    def set_callback(self, callback: Callable):
        self._on_wake = callback
    
    def start(self):
        """Start wake word listening"""
        self.is_active = True
        logger.info(f"Listening for wake word: '{self.wake_word}'")
    
    def stop(self):
        """Stop wake word listening"""
        self.is_active = False
        logger.info("Wake word listening stopped")
    
    def process_audio(self, audio_data: bytes) -> bool:
        """Process audio and check for wake word"""
        if not self.is_active:
            return False
        
        if self._recognizer:
            try:
                if self._recognizer.AcceptWaveform(audio_data):
                    result = json.loads(self._recognizer.Result())
                    text = result.get('text', '').lower()
                    if self.wake_word in text:
                        logger.info(f"Wake word detected: {self.wake_word}")
                        if self._on_wake:
                            self._on_wake()
                        return True
                else:
                    partial = json.loads(self._recognizer.PartialResult())
                    partial_text = partial.get('partial', '').lower()
                    if self.wake_word in partial_text:
                        logger.info(f"Wake word detected (partial): {self.wake_word}")
                        if self._on_wake:
                            self._on_wake()
                        return True
            except Exception as e:
                logger.error(f"Wake word process error: {e}")
        return False
    
    def update_wake_word(self, new_word: str):
        """Update wake word"""
        self.wake_word = new_word.lower()
        logger.info(f"Wake word updated to: {self.wake_word}")