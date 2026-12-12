"""
Voice Audio Handler Module
Android Audio APIs - AEC, NoiseSuppressor, Barge-In detection.
Asal recording/effects: core/audio_engine.py (AudioRecord thread).
Bolna: Android TTS (core/text_to_speech.py / android_bridge). Koi pyttsx3/pygame nahi.
"""

from typing import Dict, Any, List, Optional
from utils.logger import logger
from config.settings import settings
from core.android_bridge import IS_ANDROID, tts_speak as bridge_tts_speak, tts_stop as bridge_tts_stop
from core.audio_engine import audio_engine


def _lang_tag(language: str) -> str:
    if language and "-" in language:
        return language
    if language in ("en", "english"):
        return "en-IN"
    return "hi-IN"


class AudioHandler:
    """Manages audio input/output using Android APIs"""

    def __init__(self):
        self.audio_initialized = False
        self.aec_enabled = True
        self.noise_suppressor_enabled = True
        self.barge_in_enabled = True
        self.is_speaking = False
        self.is_listening = False
        self.voice_level = 0
        self.sample_rate = 16000
        self.channel_count = 1
        self.audio_format = "PCM_16BIT"

    def initialize_audio(self) -> bool:
        """Audio system initialize karo. Android: AudioRecord+AEC/NS engine.
        Desktop: simulation mode (flags on, asal mic nahi khulta)."""
        try:
            self.aec_enabled = bool(settings.get("aec_enabled", True))
            self.noise_suppressor_enabled = bool(settings.get("noise_suppressor_enabled", True))
            self.barge_in_enabled = bool(settings.get("barge_in_enabled", True))

            if IS_ANDROID:
                audio_engine.set_callbacks(
                    speaking_check=lambda: self.is_speaking,
                    on_barge_in=self._handle_barge_in,
                )
                audio_engine.set_aec_enabled(self.aec_enabled)
                audio_engine.set_ns_enabled(self.noise_suppressor_enabled)
                engine_ok = audio_engine.start()
                logger.info(f"Audio engine start: {engine_ok}", feature="audio_handler")
            else:
                logger.info("Audio simulation mode (desktop test)", feature="audio_handler")

            self.audio_initialized = True
            return True
        except Exception as e:
            logger.error(f"Failed to initialize audio: {e}", feature="audio_handler")
            return False

    def _handle_barge_in(self):
        """User beech me bola — bolna band karke suno (real Jarvis jaisa)"""
        try:
            logger.info("Barge-in: TTS roka, user ki baat sun raha hoon", feature="audio_handler")
            if IS_ANDROID:
                bridge_tts_stop()
            self.stop_speaking()
        except Exception as e:
            logger.error(f"Barge-in handle fail: {e}", feature="audio_handler")

    def enable_aec(self) -> bool:
        """Acoustic Echo Canceler ON (device par available ho to asal effect)"""
        try:
            self.aec_enabled = True
            settings.set("aec_enabled", True)
            audio_engine.set_aec_enabled(True)
            logger.info("AEC enabled", feature="audio_handler")
            return True
        except Exception as e:
            logger.error(f"Failed to enable AEC: {e}", feature="audio_handler")
            return False

    def disable_aec(self) -> bool:
        """Acoustic Echo Canceler OFF"""
        try:
            self.aec_enabled = False
            settings.set("aec_enabled", False)
            audio_engine.set_aec_enabled(False)
            return True
        except Exception as e:
            logger.error(f"Failed to disable AEC: {e}", feature="audio_handler")
            return False

    def enable_noise_suppressor(self) -> bool:
        """Noise Suppressor ON"""
        try:
            self.noise_suppressor_enabled = True
            settings.set("noise_suppressor_enabled", True)
            audio_engine.set_ns_enabled(True)
            logger.info("Noise Suppressor enabled", feature="audio_handler")
            return True
        except Exception as e:
            logger.error(f"Failed to enable Noise Suppressor: {e}", feature="audio_handler")
            return False

    def disable_noise_suppressor(self) -> bool:
        """Noise Suppressor OFF"""
        try:
            self.noise_suppressor_enabled = False
            settings.set("noise_suppressor_enabled", False)
            audio_engine.set_ns_enabled(False)
            return True
        except Exception as e:
            logger.error(f"Failed to disable Noise Suppressor: {e}", feature="audio_handler")
            return False

    def enable_barge_in(self) -> bool:
        """Barge-In detection ON (AI bol raha ho aur user beech me bole)"""
        try:
            self.barge_in_enabled = True
            settings.set("barge_in_enabled", True)
            logger.info("Barge-In detection enabled", feature="audio_handler")
            return True
        except Exception as e:
            logger.error(f"Failed to enable Barge-In: {e}", feature="audio_handler")
            return False

    def disable_barge_in(self) -> bool:
        """Barge-In detection OFF"""
        try:
            self.barge_in_enabled = False
            settings.set("barge_in_enabled", False)
            return True
        except Exception as e:
            logger.error(f"Failed to disable Barge-In: {e}", feature="audio_handler")
            return False

    def start_speaking(self) -> bool:
        """Mark that Jarvis is speaking"""
        try:
            self.is_speaking = True
            self.is_listening = False
            logger.info("Jarvis started speaking", feature="audio_handler")
            return True
        except Exception as e:
            logger.error(f"Failed to start speaking: {e}", feature="audio_handler")
            return False

    def stop_speaking(self) -> bool:
        """Mark that Jarvis stopped speaking"""
        try:
            self.is_speaking = False
            self.is_listening = True
            logger.info("Jarvis stopped speaking", feature="audio_handler")
            return True
        except Exception as e:
            logger.error(f"Failed to stop speaking: {e}", feature="audio_handler")
            return False

    def start_listening(self) -> bool:
        """Start listening for voice commands (lazy init included)"""
        try:
            if not self.audio_initialized:
                if not self.initialize_audio():
                    return False
            self.is_listening = True
            self.is_speaking = False
            logger.info("Started listening for voice", feature="audio_handler")
            return True
        except Exception as e:
            logger.error(f"Failed to start listening: {e}", feature="audio_handler")
            return False

    def stop_listening(self) -> bool:
        """Stop listening"""
        try:
            self.is_listening = False
            logger.info("Stopped listening", feature="audio_handler")
            return True
        except Exception as e:
            logger.error(f"Failed to stop listening: {e}", feature="audio_handler")
            return False

    def detect_barge_in(self, voice_level: float = None) -> bool:
        """Detect if user interrupted while AI is speaking.
        Voice level na diya ho to engine ka asal RMS level use karo."""
        try:
            if not self.is_speaking or not self.barge_in_enabled:
                return False
            level = voice_level if voice_level is not None else audio_engine.last_level
            if level > 0.35:
                logger.info("Barge-in detected - user interrupted while speaking", feature="audio_handler")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to detect barge-in: {e}", feature="audio_handler")
            return False

    def process_voice_input(self, audio_data: bytes) -> str:
        """Process voice input bytes (desktop/test path).
        Asal recognition Android par SpeechRecognizer se hoti hai."""
        try:
            self.voice_level = len(audio_data) / 1000.0
            if self.detect_barge_in(self.voice_level):
                self.stop_speaking()
            logger.info("Voice input processed", feature="audio_handler")
            return audio_data.decode("utf-8", errors="ignore") if isinstance(audio_data, bytes) else str(audio_data)
        except Exception as e:
            logger.error(f"Failed to process voice input: {e}", feature="audio_handler")
            return ""

    def speak_text(self, text: str, language: str = "hi") -> bool:
        """Speak text using Android TTS (feature 59)"""
        try:
            if not self.audio_initialized:
                self.initialize_audio()

            self.start_speaking()
            tag = _lang_tag(language)

            if IS_ANDROID:
                success = bridge_tts_speak(text, 1.0, 1.0, tag)
            else:
                success = True
                logger.info(f"[Desktop awaaz simulation] {text[:60]}", feature="audio_handler")

            self.stop_speaking()
            return bool(success)
        except Exception as e:
            logger.error(f"Failed to speak text: {e}", feature="audio_handler")
            return False

    def get_audio_status(self) -> Dict[str, Any]:
        """Get audio system status"""
        return {
            "initialized": self.audio_initialized,
            "aec_enabled": self.aec_enabled,
            "noise_suppressor_enabled": self.noise_suppressor_enabled,
            "barge_in_enabled": self.barge_in_enabled,
            "is_speaking": self.is_speaking,
            "is_listening": self.is_listening,
            "voice_level": self.voice_level,
            "sample_rate": self.sample_rate,
            "android": IS_ANDROID,
            "engine": audio_engine.get_status(),
            "api": "Android Audio APIs (AcousticEchoCanceler, NoiseSuppressor)"
        }

    def test_audio(self) -> bool:
        """Test audio system"""
        try:
            test_text = "Sir, audio system test ho raha hai. Aapko awaaz aa rahi hai ya nahi?"
            return self.speak_text(test_text)
        except Exception as e:
            logger.error(f"Audio test failed: {e}", feature="audio_handler")
            return False


# Global audio handler instance
audio_handler = AudioHandler()
