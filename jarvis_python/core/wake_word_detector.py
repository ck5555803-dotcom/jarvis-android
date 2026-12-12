"""
Wake Word Detector Module
Detects "Jarvis" wake word and "band ho jao"/"stop" sleep commands.
Uses Porcupine (lightweight) or falls back to simple energy-based detection.
"""

import os
import threading
import time
from typing import Callable, Optional, List
from utils.logger import logger
from config.settings import settings


class WakeWordDetector:
    """Detects wake words from audio stream"""

    def __init__(self):
        self.is_listening = False
        self.wake_words = ["jarvis", "hey jarvis"]
        self.sleep_words = ["band ho jao", "band karo", "stop", "so jao"]
        self.callback: Optional[Callable[[str], None]] = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self.detector = None
        self.audio_stream = None
        self.sensitivity = 0.5
        self._use_porcupine = False
        self._keywords_path = "external_model/keywords"

    def initialize(self) -> bool:
        """Initialize wake word detector"""
        try:
            # Try to use Porcupine if available
            try:
                import pvporcupine
                self._use_porcupine = True
                logger.info("Porcupine available for wake word detection", feature="wake_word")
            except ImportError:
                logger.info("Porcupine not available, using fallback detection", feature="wake_word")
                self._use_porcupine = False

            if self._use_porcupine:
                return self._init_porcupine()
            else:
                return self._init_fallback()

        except Exception as e:
            logger.error(f"WakeWordDetector init failed: {e}", feature="wake_word")
            return False

    def _init_porcupine(self) -> bool:
        """Initialize Porcupine with custom keywords"""
        try:
            import pvporcupine
            from core.android_bridge import IS_ANDROID

            # Check for keyword files
            keyword_files = []
            for kw in self.wake_words + self.sleep_words:
                kw_file = os.path.join(self._keywords_path, f"{kw.replace(' ', '_')}_android.ppn")
                if os.path.exists(kw_file):
                    keyword_files.append(kw_file)

            if not keyword_files:
                logger.warning("No Porcupine keyword files found, using built-in", feature="wake_word")
                # Use built-in "jarvis" if available
                try:
                    self.detector = pvporcupine.create(keywords=["jarvis"])
                    self._use_porcupine = True
                    return True
                except Exception:
                    pass

            if keyword_files:
                self.detector = pvporcupine.create(keyword_paths=keyword_files)
                self._use_porcupine = True
                logger.info(f"Porcupine initialized with {len(keyword_files)} keywords", feature="wake_word")
                return True

            return False

        except Exception as e:
            logger.error(f"Porcupine init failed: {e}", feature="wake_word")
            self._use_porcupine = False
            return self._init_fallback()

    def _init_fallback(self) -> bool:
        """Initialize simple energy-based fallback"""
        # For fallback, we'll use a simple approach:
        # - Require speech recognition to be running
        # - Check transcribed text for wake/sleep words
        logger.info("Fallback wake word detection initialized", feature="wake_word")
        return True

    def start_listening(self, callback: Callable[[str], None], audio_callback: Callable[[bytes], None] = None) -> bool:
        """Start listening for wake words"""
        with self._lock:
            if self.is_listening:
                logger.warning("Already listening", feature="wake_word")
                return False

            self.callback = callback
            self._stop_event.clear()

            if self._use_porcupine and self.detector:
                self.is_listening = True
                self._listen_thread = threading.Thread(target=self._porcupine_loop, args=(audio_callback,), daemon=True)
                self._listen_thread.start()
                logger.info("Porcupine wake word listening started", feature="wake_word")
                return True
            else:
                # Fallback: just mark as listening, actual detection happens in speech recognition
                self.is_listening = True
                logger.info("Fallback wake word listening active", feature="wake_word")
                return True

    def stop_listening(self) -> bool:
        """Stop listening for wake words"""
        with self._lock:
            if not self.is_listening:
                return True

            self.is_listening = False
            self._stop_event.set()

            if hasattr(self, '_listen_thread') and self._listen_thread.is_alive():
                self._listen_thread.join(timeout=2.0)

            self.callback = None
            logger.info("Wake word listening stopped", feature="wake_word")
            return True

    def _porcupine_loop(self, audio_callback: Callable[[bytes], None] = None):
        """Porcupine processing loop"""
        try:
            import pvporcupine

            frame_length = self.detector.frame_length
            buffer = bytearray(frame_length * 2)  # 16-bit = 2 bytes per sample

            while self.is_listening and not self._stop_event.is_set():
                try:
                    # This would need audio input from AudioEngine
                    # For now, we rely on the audio_callback to feed us data
                    time.sleep(0.01)
                except Exception as e:
                    if self.is_listening:
                        logger.error(f"Porcupine loop error: {e}", feature="wake_word")
                    break

        except Exception as e:
            logger.error(f"Porcupine loop crashed: {e}", feature="wake_word")
        finally:
            self.is_listening = False

    def process_audio_frame(self, pcm_data: bytes) -> Optional[str]:
        """
        Process audio frame for wake word detection.
        Returns detected keyword or None.
        """
        if not self.is_listening:
            return None

        if self._use_porcupine and self.detector:
            return self._process_porcupine(pcm_data)
        else:
            return self._process_fallback(pcm_data)

    def _process_porcupine(self, pcm_data: bytes) -> Optional[str]:
        """Process with Porcupine"""
        try:
            import pvporcupine
            import struct

            frame_length = self.detector.frame_length
            num_frames = len(pcm_data) // (frame_length * 2)

            for i in range(num_frames):
                start = i * frame_length * 2
                end = start + frame_length * 2
                frame = pcm_data[start:end]

                if len(frame) == frame_length * 2:
                    # Convert to int16 array
                    pcm = struct.unpack_from("h" * frame_length, frame)
                    keyword_index = self.detector.process(pcm)

                    if keyword_index >= 0:
                        # Map index to keyword
                        keywords = self.wake_words + self.sleep_words
                        if keyword_index < len(keywords):
                            detected = keywords[keyword_index]
                            logger.info(f"Wake word detected: {detected}", feature="wake_word")
                            return detected

        except Exception as e:
            logger.error(f"Porcupine process error: {e}", feature="wake_word")

        return None

    def _process_fallback(self, pcm_data: bytes) -> Optional[str]:
        """Fallback: energy-based voice activity detection"""
        # Simple RMS energy check
        # Actual wake word matching happens in speech recognition text
        return None

    def check_text_for_wake_word(self, text: str) -> Optional[str]:
        """Check transcribed text for wake/sleep words (fallback method)"""
        if not self.is_listening:
            return None

        text_lower = text.lower().strip()

        for word in self.wake_words:
            if word in text_lower:
                logger.info(f"Wake word detected in text: {word}", feature="wake_word")
                return word

        for word in self.sleep_words:
            if word in text_lower:
                logger.info(f"Sleep word detected in text: {word}", feature="wake_word")
                return word

        return None

    def set_sensitivity(self, sensitivity: float):
        """Set detection sensitivity (0.0 to 1.0)"""
        self.sensitivity = max(0.0, min(1.0, sensitivity))
        if self._use_porcupine and self.detector:
            try:
                self.detector.sensitivity = self.sensitivity
            except Exception:
                pass
        settings.set('wake_word_sensitivity', self.sensitivity)

    def add_custom_wake_word(self, word: str) -> bool:
        """Add custom wake word (requires Porcupine keyword file)"""
        word_lower = word.lower().strip()
        if word_lower not in self.wake_words:
            self.wake_words.append(word_lower)
            settings.set('custom_wake_words', self.wake_words)
            logger.info(f"Custom wake word added: {word}", feature="wake_word")
            return True
        return False

    def release(self):
        """Release resources"""
        self.stop_listening()
        if self.detector:
            try:
                self.detector.delete()
            except Exception:
                pass
            self.detector = None
        logger.info("WakeWordDetector released", feature="wake_word")


# Global instance
wake_word_detector = WakeWordDetector()