"""
Text-to-Speech Module
Android TTS (com.jarvis.ai.JarvisTTS) — no pyttsx3 or pygame (feature 59)
Desktop par simulation mode: java call nahi, sirf log.
"""

from typing import Dict, Any, Optional
from utils.logger import logger
from config.settings import settings
from core.audio_handler import audio_handler
from core.android_bridge import IS_ANDROID, tts_init, tts_speak, tts_stop


def _resolve_language(language: Optional[str] = None) -> str:
    """'hindi_english'/'hindi' -> hi-IN, 'english' -> en-IN, tag seedha pass"""
    if language and "-" in language:
        return language
    setting = language or settings.get("language", "hindi_english")
    if setting in ("english", "en", "en-IN", "en-US"):
        return "en-IN" if setting != "en-US" else "en-US"
    return "hi-IN"


class TextToSpeech:
    """Text-to-speech using Android TTS APIs"""

    def __init__(self):
        self.tts_initialized = False
        self.language = "hi-IN"
        self.rate = 1.0
        self.pitch = 1.0
        self.voice_type = "default"
        self.is_speaking = False

    def initialize(self) -> bool:
        """Android TTS initialize karo (desktop par simulation mode)"""
        try:
            self.language = _resolve_language()
            self.rate = float(settings.get("tts_rate", 1.0))
            self.pitch = float(settings.get("tts_pitch", 1.0))
            self.voice_type = settings.get("tts_voice", "default")
            if IS_ANDROID:
                self.tts_initialized = tts_init()
            else:
                self.tts_initialized = True
            logger.info(f"Android TTS initialized (android={IS_ANDROID})", feature="text_to_speech")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize TTS: {e}", feature="text_to_speech")
            return False

    def _ensure_initialized(self) -> bool:
        if not self.tts_initialized:
            return self.initialize()
        return True

    def speak(self, text: str, language: str = None, wait: bool = True) -> bool:
        """Text bolo. Android: asal TTS. Desktop: audio_handler simulation."""
        try:
            if not text:
                return False
            if not self._ensure_initialized():
                return False

            lang = _resolve_language(language)

            if IS_ANDROID:
                audio_handler.start_speaking()
                success = tts_speak(text, self.rate, self.pitch, lang)
                self.is_speaking = bool(success)
                if not success:
                    audio_handler.stop_speaking()
            else:
                success = audio_handler.speak_text(text, language=lang)
                self.is_speaking = bool(success)

            if success:
                logger.info(f"Spoke text: {text[:50]}...", feature="text_to_speech")
            return bool(success)
        except Exception as e:
            logger.error(f"Failed to speak text: {e}", feature="text_to_speech")
            self.is_speaking = False
            return False

    def speak_emergency(self, text: str) -> bool:
        """Emergency text bolo (QUEUE_FLUSH — Java helper me pehle se flush hai)"""
        try:
            return self.speak(text, language=self.language)
        except Exception as e:
            logger.error(f"Failed to speak emergency text: {e}", feature="text_to_speech")
            return False

    def set_language(self, language: str) -> bool:
        """TTS bhasha set karo (hi-IN/en-IN/en-US ya hindi/english naam)"""
        try:
            tag = _resolve_language(language)
            if language not in ("hi-IN", "en-IN", "en-US", "default", "hindi", "english", "hindi_english"):
                logger.error(f"Invalid language: {language}", feature="text_to_speech")
                return False
            self.language = tag
            settings.set("tts_language", tag)
            settings.set("tts_voice", language)
            logger.info(f"TTS language set to: {tag}", feature="text_to_speech")
            return True
        except Exception as e:
            logger.error(f"Failed to set language: {e}", feature="text_to_speech")
            return False

    def set_rate(self, rate: float) -> bool:
        """Bolne ki speed set karo"""
        try:
            if rate < 0.5 or rate > 2.0:
                logger.error(f"Invalid rate: {rate}", feature="text_to_speech")
                return False
            self.rate = rate
            settings.set("tts_rate", rate)
            logger.info(f"TTS rate set to: {rate}", feature="text_to_speech")
            return True
        except Exception as e:
            logger.error(f"Failed to set rate: {e}", feature="text_to_speech")
            return False

    def set_pitch(self, pitch: float) -> bool:
        """Awaaz ka pitch set karo"""
        try:
            if pitch < 0.5 or pitch > 2.0:
                logger.error(f"Invalid pitch: {pitch}", feature="text_to_speech")
                return False
            self.pitch = pitch
            settings.set("tts_pitch", pitch)
            logger.info(f"TTS pitch set to: {pitch}", feature="text_to_speech")
            return True
        except Exception as e:
            logger.error(f"Failed to set pitch: {e}", feature="text_to_speech")
            return False

    def set_voice_type(self, voice_type: str) -> bool:
        """Voice type set karo (male/female/default). Android device voices
        list karna Phase 3 hai — abhi sirf preference save hoti hai."""
        try:
            valid_types = ["default", "male", "female"]
            if voice_type not in valid_types:
                logger.error(f"Invalid voice type: {voice_type}", feature="text_to_speech")
                return False
            self.voice_type = voice_type
            settings.set("tts_voice_type", voice_type)
            logger.info(f"TTS voice type set to: {voice_type}", feature="text_to_speech")
            return True
        except Exception as e:
            logger.error(f"Failed to set voice type: {e}", feature="text_to_speech")
            return False

    def stop(self) -> bool:
        """Bolna turant band karo (barge-in)"""
        try:
            self.is_speaking = False
            if IS_ANDROID:
                tts_stop()
            audio_handler.stop_speaking()
            logger.info("TTS stopped", feature="text_to_speech")
            return True
        except Exception as e:
            logger.error(f"Failed to stop TTS: {e}", feature="text_to_speech")
            return False

    def is_available(self) -> bool:
        """Check if TTS is available"""
        return self.tts_initialized or IS_ANDROID

    def get_status(self) -> Dict[str, Any]:
        """Get TTS status"""
        return {
            "initialized": self.tts_initialized,
            "language": self.language,
            "rate": self.rate,
            "pitch": self.pitch,
            "voice_type": self.voice_type,
            "is_speaking": self.is_speaking,
            "android": IS_ANDROID,
            "api": "Android TextToSpeech (no pyttsx3/pygame)"
        }


# Global TTS instance
tts = TextToSpeech()
