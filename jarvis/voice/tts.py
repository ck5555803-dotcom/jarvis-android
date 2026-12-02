#!/usr/bin/env python3
"""Android TTS Wrapper - Native TextToSpeech via pyjnius"""
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class AndroidTTS:
    """Android TextToSpeech wrapper with Hindi/English support"""
    
    def __init__(self, language: str = "hi-IN", gender: str = "male", 
                 speed: float = 1.0, pitch: float = 1.0):
        self.language = language
        self.gender = gender
        self.speed = speed
        self.pitch = pitch
        self.tts = None
        self.is_speaking = False
        self._on_complete = None
        self._init_tts()
    
    def _init_tts(self):
        """Initialize Android TTS engine"""
        try:
            from jnius import autoclass
            Context = autoclass('android.content.Context')
            TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
            Locale = autoclass('java.util.Locale')
            
            # Need activity context
            from android import activity
            self.tts = TextToSpeech(activity, None)
            
            # Set language
            locale = Locale(self.language.split('-')[0], self.language.split('-')[1])
            result = self.tts.setLanguage(locale)
            if result == TextToSpeech.LANG_MISSING_DATA or result == TextToSpeech.LANG_NOT_SUPPORTED:
                logger.warning(f"Language {self.language} not supported, falling back to en-US")
                self.tts.setLanguage(Locale('en', 'US'))
            
            self.tts.setSpeechRate(self.speed)
            self.tts.setPitch(self.pitch)
            
            # Set utterance progress listener
            UtteranceProgressListener = autoclass('android.speech.tts.UtteranceProgressListener')
            listener = UtteranceProgressListener()
            listener.onDone = lambda utteranceId: self._on_speech_done()
            listener.onError = lambda utteranceId: self._on_speech_error()
            self.tts.setOnUtteranceProgressListener(listener)
            
            logger.info(f"TTS initialized: {self.language}, {self.gender}")
        except Exception as e:
            logger.error(f"TTS init failed: {e}")
            self.tts = None
    
    def speak(self, text: str, on_complete: Optional[Callable] = None):
        """Speak text with queue flush"""
        if not self.tts:
            logger.warning("TTS not initialized")
            return
        
        self.is_speaking = True
        self._on_complete = on_complete
        
        try:
            from jnius import autoclass
            TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
            HashMap = autoclass('java.util.HashMap')
            params = HashMap()
            params.put(TextToSpeech.Engine.KEY_PARAM_UTTERANCE_ID, "jarvis_utterance")
            self.tts.speak(text, TextToSpeech.QUEUE_FLUSH, params)
        except Exception as e:
            logger.error(f"TTS speak failed: {e}")
            self.is_speaking = False
    
    def stop(self):
        """Stop current speech"""
        if self.tts:
            self.tts.stop()
            self.is_speaking = False
    
    def _on_speech_done(self):
        self.is_speaking = False
        if self._on_complete:
            self._on_complete()
    
    def _on_speech_error(self):
        self.is_speaking = False
        logger.error("TTS speech error")
    
    def set_language(self, lang_code: str):
        """Change TTS language (hi-IN, en-IN, en-US)"""
        self.language = lang_code
        if self.tts:
            try:
                from jnius import autoclass
                Locale = autoclass('java.util.Locale')
                parts = lang_code.split('-')
                locale = Locale(parts[0], parts[1])
                self.tts.setLanguage(locale)
            except Exception as e:
                logger.error(f"Failed to set language: {e}")
    
    def set_voice_gender(self, gender: str):
        """Set voice gender"""
        self.gender = gender
        # Android TTS voice selection varies by engine
        logger.info(f"Voice gender set to: {gender}")
    
    def shutdown(self):
        """Shutdown TTS engine"""
        if self.tts:
            self.tts.stop()
            self.tts.shutdown()
            self.tts = None