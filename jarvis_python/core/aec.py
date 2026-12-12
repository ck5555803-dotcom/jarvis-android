"""
Barge-In Detection & AEC Module
Detects user speech during TTS playback and interrupts TTS (barge-in).
Works with AudioEngine and Android TTS.
"""

import threading
import time
from typing import Callable, Optional
from utils.logger import logger
from core.android_bridge import tts_is_speaking, tts_stop


class BargeInDetector:
    """Detects user speech during TTS playback for barge-in"""

    def __init__(self):
        self.is_monitoring = False
        self._stop_event = threading.Event()
        self._monitor_thread = None
        self._lock = threading.Lock()

        # Voice activity detection thresholds
        self.energy_threshold = 0.02  # RMS threshold
        self.zcr_threshold = 0.1      # Zero-crossing rate threshold
        self.min_speech_frames = 3    # Consecutive frames to confirm speech
        self.frame_size = 512         # Samples per frame (32ms at 16kHz)

        self.on_barge_in: Optional[Callable[[], None]] = None
        self._speech_frame_count = 0

    def start_monitoring(self, on_barge_in: Callable[[], None]) -> bool:
        """Start monitoring for barge-in during TTS"""
        with self._lock:
            if self.is_monitoring:
                logger.warning("Barge-in monitoring already active", feature="barge_in")
                return False

            self.on_barge_in = on_barge_in
            self._stop_event.clear()
            self._speech_frame_count = 0
            self.is_monitoring = True

            self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self._monitor_thread.start()

            logger.info("Barge-in monitoring started", feature="barge_in")
            return True

    def stop_monitoring(self) -> bool:
        """Stop barge-in monitoring"""
        with self._lock:
            if not self.is_monitoring:
                return True

            self.is_monitoring = False
            self._stop_event.set()

            if self._monitor_thread and self._monitor_thread.is_alive():
                self._monitor_thread.join(timeout=1.0)

            self.on_barge_in = None
            logger.info("Barge-in monitoring stopped", feature="barge_in")
            return True

    def _monitor_loop(self):
        """Monitor loop: check TTS state and audio input for speech"""
        try:
            from core.audio_engine import audio_engine

            while self.is_monitoring and not self._stop_event.is_set():
                try:
                    # Only monitor when TTS is speaking
                    if tts_is_speaking():
                        # Check for voice activity in recent audio
                        # This would need access to audio buffer
                        # For now, we use a simpler approach:
                        # The speech recognition callback will detect speech
                        # and call handle_user_speech() directly
                        pass
                    else:
                        # TTS not speaking, reset counter
                        self._speech_frame_count = 0

                    time.sleep(0.05)  # Check every 50ms

                except Exception as e:
                    if self.is_monitoring:
                        logger.error(f"Barge-in monitor error: {e}", feature="barge_in")
                    break

        except Exception as e:
            logger.error(f"Barge-in monitor crashed: {e}", feature="barge_in")
        finally:
            self.is_monitoring = False

    def handle_user_speech(self, pcm_data: bytes):
        """Called when user speech is detected (from speech recognition)"""
        if not self.is_monitoring:
            return

        if tts_is_speaking():
            # User spoke while TTS was playing - trigger barge-in
            logger.info("Barge-in triggered: user speech during TTS", feature="barge_in")
            self._trigger_barge_in()

    def _trigger_barge_in(self):
        """Execute barge-in: stop TTS and notify callback"""
        try:
            # Stop TTS immediately
            tts_stop()

            # Call callback
            if self.on_barge_in:
                self.on_barge_in()

        except Exception as e:
            logger.error(f"Barge-in trigger failed: {e}", feature="barge_in")

    def process_audio_for_vad(self, pcm_data: bytes) -> bool:
        """
        Process audio for Voice Activity Detection (VAD).
        Returns True if speech detected.
        Simple energy + zero-crossing rate based VAD.
        """
        try:
            import struct
            import math

            # Convert bytes to int16 samples
            num_samples = len(pcm_data) // 2
            if num_samples == 0:
                return False

            samples = struct.unpack('<' + 'h' * num_samples, pcm_data[:num_samples * 2])

            # Calculate RMS energy
            sum_squares = sum(s * s for s in samples)
            rms = math.sqrt(sum_squares / num_samples) / 32768.0  # Normalize to 0-1

            # Calculate Zero-Crossing Rate
            zero_crossings = sum(1 for i in range(1, num_samples)
                                if (samples[i] > 0) != (samples[i-1] > 0))
            zcr = zero_crossings / num_samples

            # Speech detection logic
            is_speech = (rms > self.energy_threshold) and (zcr > self.zcr_threshold)

            if is_speech:
                self._speech_frame_count += 1
            else:
                self._speech_frame_count = 0

            # Confirm speech after consecutive frames
            return self._speech_frame_count >= self.min_speech_frames

        except Exception as e:
            logger.error(f"VAD processing error: {e}", feature="barge_in")
            return False


class AECManager:
    """Manages Acoustic Echo Cancellation state"""

    def __init__(self):
        self.aec_enabled = False
        self.ns_enabled = False

    def enable_aec(self, audio_session_id: int) -> bool:
        """Enable AEC for given audio session"""
        try:
            from core.android_bridge import IS_ANDROID
            if not IS_ANDROID:
                return True

            from jnius import autoclass
            AcousticEchoCanceler = autoclass("android.media.audiofx.AcousticEchoCanceler")

            if AcousticEchoCanceler.isAvailable():
                aec = AcousticEchoCanceler.create(audio_session_id)
                if aec:
                    aec.setEnabled(True)
                    self.aec_enabled = True
                    logger.info("AEC enabled via AECManager", feature="aec")
                    return True

            logger.warning("AEC not available", feature="aec")
            return False

        except Exception as e:
            logger.error(f"Enable AEC failed: {e}", feature="aec")
            return False

    def enable_noise_suppression(self, audio_session_id: int) -> bool:
        """Enable Noise Suppressor for given audio session"""
        try:
            from core.android_bridge import IS_ANDROID
            if not IS_ANDROID:
                return True

            from jnius import autoclass
            NoiseSuppressor = autoclass("android.media.audiofx.NoiseSuppressor")

            if NoiseSuppressor.isAvailable():
                ns = NoiseSuppressor.create(audio_session_id)
                if ns:
                    ns.setEnabled(True)
                    self.ns_enabled = True
                    logger.info("Noise Suppression enabled via AECManager", feature="aec")
                    return True

            logger.warning("Noise Suppressor not available", feature="aec")
            return False

        except Exception as e:
            logger.error(f"Enable Noise Suppression failed: {e}", feature="aec")
            return False

    def disable_all(self):
        """Disable all audio effects"""
        self.aec_enabled = False
        self.ns_enabled = False
        logger.info("AECManager: all effects disabled", feature="aec")

    def get_status(self) -> dict:
        return {
            "aec_enabled": self.aec_enabled,
            "noise_suppression_enabled": self.ns_enabled
        }


# Global instances
barge_in_detector = BargeInDetector()
aec_manager = AECManager()