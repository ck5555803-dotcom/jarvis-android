#!/usr/bin/env python3
"""Speech Recognition - Vosk offline + Android SpeechRecognizer online"""
import logging
import json
import os
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class VoskSTT:
    """Offline speech recognition using Vosk"""
    
    def __init__(self, model_path: str, sample_rate: int = 16000):
        self.model_path = model_path
        self.sample_rate = sample_rate
        self.model = None
        self.recognizer = None
        self.is_listening = False
        self._callback = None
        
    def load_model(self) -> bool:
        """Load Vosk model"""
        if not os.path.exists(self.model_path):
            logger.error(f"Vosk model not found: {self.model_path}")
            return False
        try:
            from vosk import Model, KaldiRecognizer
            self.model = Model(self.model_path)
            self.recognizer = KaldiRecognizer(self.model, self.sample_rate)
            logger.info(f"Vosk model loaded: {self.model_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to load Vosk: {e}")
            return False
    
    def start_listening(self, callback: Callable):
        """Start continuous listening"""
        self._callback = callback
        self.is_listening = True
        logger.info("Vosk listening started")
    
    def process_audio(self, audio_data: bytes) -> Optional[str]:
        """Process audio chunk and return recognized text"""
        if not self.recognizer:
            return None
        try:
            if self.recognizer.AcceptWaveform(audio_data):
                result = json.loads(self.recognizer.Result())
                text = result.get('text', '')
                if text and self._callback:
                    self._callback(text)
                return text
            else:
                partial = json.loads(self.recognizer.PartialResult())
                return partial.get('partial', '')
        except Exception as e:
            logger.error(f"Vosk process error: {e}")
            return None
    
    def stop_listening(self):
        self.is_listening = False
        if self.recognizer:
            self.recognizer.Reset()
        logger.info("Vosk listening stopped")


class AndroidSpeechRecognizer:
    """Online speech recognition via Android SpeechRecognizer"""
    
    def __init__(self, language: str = "hi-IN"):
        self.language = language
        self.recognizer = None
        self.is_listening = False
        self._callback = None
        self._error_callback = None
        
    def init(self):
        """Initialize Android SpeechRecognizer"""
        try:
            from jnius import autoclass
            Context = autoclass('android.content.Context')
            SpeechRecognizer = autoclass('android.speech.SpeechRecognizer')
            Intent = autoclass('android.content.Intent')
            RecognizerIntent = autoclass('android.speech.RecognizerIntent')
            
            from android import activity
            self.recognizer = SpeechRecognizer.createSpeechRecognizer(activity)
            
            listener = autoclass('android.speech.RecognitionListener')()
            # Implement listener callbacks
            self.recognizer.setRecognitionListener(listener)
            logger.info("Android SpeechRecognizer initialized")
        except Exception as e:
            logger.error(f"SpeechRecognizer init failed: {e}")
    
    def start_listening(self, callback: Callable, error_callback: Optional[Callable] = None):
        """Start listening"""
        self._callback = callback
        self._error_callback = error_callback
        self.is_listening = True
        
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            RecognizerIntent = autoclass('android.speech.RecognizerIntent')
            
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, self.language)
            intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, True)
            self.recognizer.startListening(intent)
            logger.info("SpeechRecognizer started")
        except Exception as e:
            logger.error(f"Failed to start listening: {e}")
            if self._error_callback:
                self._error_callback(str(e))
    
    def stop_listening(self):
        if self.recognizer:
            self.recognizer.stopListening()
        self.is_listening = False
        logger.info("SpeechRecognizer stopped")