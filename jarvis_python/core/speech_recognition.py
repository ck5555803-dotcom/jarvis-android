"""
Speech Recognition Module
Handles voice command recognition with Hindi/English support
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from utils.logger import logger
from config.settings import settings
from core.audio_handler import audio_handler
from core.audio_engine import audio_engine
from core import android_bridge


class SpeechRecognition:
    """Handles speech recognition for voice commands"""

    def __init__(self):
        self.is_listening = False
        self.language = "hi-IN"  # Hindi-English mix
        self.recognized_commands = []
        self.wake_word = "jarvis"
        self.wake_word_detected = False
        self.command_history = []

    def initialize(self) -> bool:
        """Initialize speech recognition"""
        try:
            self.language = settings.get('language', 'hindi_english')
            logger.info("Speech recognition initialized", feature="speech_recognition")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize speech recognition: {e}", feature="speech_recognition")
            return False

    def _lang_tag(self) -> str:
        """Settings bhasha ko Android tag me badlo"""
        if self.language in ("english", "en"):
            return "en-IN"
        return "hi-IN"

    def start_listening(self) -> bool:
        """Start listening for voice commands"""
        try:
            if not audio_handler.audio_initialized:
                audio_handler.initialize_audio()

            if android_bridge.IS_ANDROID:
                audio_engine.pause()
                started = android_bridge.speech_start(self._lang_tag())
                self.is_listening = bool(started)
                if started:
                    audio_handler.is_listening = True
                    logger.info("Android SpeechRecognizer sun raha hai", feature="speech_recognition")
                return self.is_listening

            self.is_listening = True
            audio_handler.start_listening()
            logger.info("Started listening for voice commands", feature="speech_recognition")
            return True
        except Exception as e:
            logger.error(f"Failed to start listening: {e}", feature="speech_recognition")
            return False

    def stop_listening(self) -> bool:
        """Stop listening"""
        try:
            if android_bridge.IS_ANDROID:
                android_bridge.speech_cancel()
                audio_engine.resume()
            self.is_listening = False
            audio_handler.stop_listening()
            logger.info("Stopped listening", feature="speech_recognition")
            return True
        except Exception as e:
            logger.error(f"Failed to stop listening: {e}", feature="speech_recognition")
            return False

    def _store_command(self, text: str):
        """Recognized command history me rakho"""
        self.command_history.append({
            "text": text,
            "timestamp": datetime.now().isoformat(),
            "language": self.language
        })
        if len(self.command_history) > 100:
            self.command_history = self.command_history[-100:]

    def recognize_speech(self, audio_data: bytes) -> str:
        """Recognize speech from audio data (desktop/test path)"""
        try:
            text = audio_handler.process_voice_input(audio_data)
            self._store_command(text)
            logger.info(f"Recognized speech: {text[:50]}...", feature="speech_recognition")
            return text
        except Exception as e:
            logger.error(f"Failed to recognize speech: {e}", feature="speech_recognition")
            return ""

    def poll_recognition(self) -> Optional[str]:
        """Android recognizer ka result check karo (Kivy Clock se poll karo).
        None = abhi sun raha hai, '' = error/khaali, text = mil gaya."""
        try:
            if not android_bridge.IS_ANDROID:
                return None
            state = android_bridge.speech_state()
            if state == android_bridge.SPEECH_DONE:
                text = android_bridge.speech_poll() or ""
                self._store_command(text)
                self.is_listening = False
                audio_engine.resume()
                logger.info(f"Recognized speech: {text[:50]}...", feature="speech_recognition")
                return text
            if state == android_bridge.SPEECH_ERROR:
                self.is_listening = False
                audio_engine.resume()
                return ""
            return None
        except Exception as e:
            logger.error(f"Failed to poll recognition: {e}", feature="speech_recognition")
            return ""

    def detect_wake_word(self, text: str) -> bool:
        """Detect if wake word (Jarvis) is in text"""
        try:
            if self.wake_word.lower() in text.lower():
                self.wake_word_detected = True
                logger.info(f"Wake word detected: {self.wake_word}", feature="speech_recognition")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to detect wake word: {e}", feature="speech_recognition")
            return False

    def stop_command(self, text: str) -> bool:
        """Check if text contains stop command"""
        try:
            stop_words = ["band ho jao", "band karo", "stop", "exit", "quit"]
            for word in stop_words:
                if word in text.lower():
                    logger.info(f"Stop command detected: {word}", feature="speech_recognition")
                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to check stop command: {e}", feature="speech_recognition")
            return False

    def chat_mode_command(self, text: str) -> bool:
        """Check if text contains chat mode command"""
        try:
            if "chat mode" in text.lower():
                logger.info("Chat mode command detected", feature="speech_recognition")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to check chat mode command: {e}", feature="speech_recognition")
            return False

    def voice_mode_command(self, text: str) -> bool:
        """Check if text contains voice mode command"""
        try:
            if "voice mode" in text.lower():
                logger.info("Voice mode command detected", feature="speech_recognition")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to check voice mode command: {e}", feature="speech_recognition")
            return False

    def get_command_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get command history"""
        return self.command_history[-limit:] if len(self.command_history) > limit else self.command_history

    def clear_command_history(self) -> bool:
        """Clear command history"""
        try:
            self.command_history = []
            return True
        except Exception as e:
            logger.error(f"Failed to clear command history: {e}", feature="speech_recognition")
            return False

    def set_language(self, language: str) -> bool:
        """Set recognition language"""
        try:
            valid_languages = ["hindi_english", "hindi", "english"]
            if language not in valid_languages:
                logger.error(f"Invalid language: {language}", feature="speech_recognition")
                return False

            self.language = language
            settings.set('language', language)
            logger.info(f"Recognition language set to: {language}", feature="speech_recognition")
            return True
        except Exception as e:
            logger.error(f"Failed to set language: {e}", feature="speech_recognition")
            return False

    def get_status(self) -> Dict[str, Any]:
        """Get speech recognition status"""
        return {
            "is_listening": self.is_listening,
            "language": self.language,
            "wake_word": self.wake_word,
            "wake_word_detected": self.wake_word_detected,
            "commands_recognized": len(self.command_history),
            "api": "Android SpeechRecognizer"
        }


# Global speech recognition instance
speech_recognition = SpeechRecognition()