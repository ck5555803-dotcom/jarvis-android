"""
Audio Engine Module
Handles audio input with AEC (Acoustic Echo Cancellation) and Noise Suppression.
Uses Android AudioRecord via PyJNIus.
"""

import os
import threading
import time
from typing import Callable, Optional, List
from utils.logger import logger


class AudioEngine:
    """Manages audio recording with AEC and noise suppression"""

    def __init__(self):
        self.is_recording = False
        self.sample_rate = 16000
        self.channels = 1
        self.audio_format = 2  # ENCODING_PCM_16BIT
        self.buffer_size = 0
        self.audio_record = None
        self.record_thread = None
        self.callback: Optional[Callable[[bytes], None]] = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()

    def initialize(self) -> bool:
        """Initialize AudioRecord with AEC and Noise Suppressor"""
        try:
            from core.android_bridge import IS_ANDROID
            if not IS_ANDROID:
                logger.info("AudioEngine: Not on Android, using stub", feature="audio_engine")
                return True

            from jnius import autoclass
            AudioRecord = autoclass("android.media.AudioRecord")
            MediaRecorder = autoclass("android.media.MediaRecorder")
            AudioFormat = autoclass("android.media.AudioFormat")
            AcousticEchoCanceler = autoclass("android.media.audiofx.AcousticEchoCanceler")
            NoiseSuppressor = autoclass("android.media.audiofx.NoiseSuppressor")

            # Calculate buffer size
            self.buffer_size = AudioRecord.getMinBufferSize(
                self.sample_rate,
                AudioFormat.CHANNEL_IN_MONO,
                AudioFormat.ENCODING_PCM_16BIT
            )

            if self.buffer_size <= 0:
                logger.error("Invalid buffer size", feature="audio_engine")
                return False

            # Create AudioRecord with VOICE_COMMUNICATION for built-in AEC
            self.audio_record = AudioRecord(
                MediaRecorder.AudioSource.VOICE_COMMUNICATION,
                self.sample_rate,
                AudioFormat.CHANNEL_IN_MONO,
                AudioFormat.ENCODING_PCM_16BIT,
                self.buffer_size * 2
            )

            if self.audio_record.getState() != AudioRecord.STATE_INITIALIZED:
                logger.error("AudioRecord failed to initialize", feature="audio_engine")
                return False

            # Enable Acoustic Echo Canceler
            if AcousticEchoCanceler.isAvailable():
                aec = AcousticEchoCanceler.create(self.audio_record.getAudioSessionId())
                if aec:
                    aec.setEnabled(True)
                    logger.info("AEC enabled", feature="audio_engine")
                else:
                    logger.warning("AEC create failed", feature="audio_engine")
            else:
                logger.warning("AEC not available on this device", feature="audio_engine")

            # Enable Noise Suppressor
            if NoiseSuppressor.isAvailable():
                ns = NoiseSuppressor.create(self.audio_record.getAudioSessionId())
                if ns:
                    ns.setEnabled(True)
                    logger.info("Noise Suppressor enabled", feature="audio_engine")
                else:
                    logger.warning("Noise Suppressor create failed", feature="audio_engine")
            else:
                logger.warning("Noise Suppressor not available", feature="audio_engine")

            logger.info(f"AudioEngine initialized: {self.sample_rate}Hz, buffer={self.buffer_size}", feature="audio_engine")
            return True

        except Exception as e:
            logger.error(f"AudioEngine initialize failed: {e}", feature="audio_engine")
            return False

    def start_recording(self, callback: Callable[[bytes], None]) -> bool:
        """Start recording audio, callback receives PCM16 chunks"""
        with self._lock:
            if self.is_recording:
                logger.warning("Already recording", feature="audio_engine")
                return False

            if not self.audio_record:
                if not self.initialize():
                    return False

            try:
                self.audio_record.startRecording()
                self.is_recording = True
                self.callback = callback
                self._stop_event.clear()

                self.record_thread = threading.Thread(target=self._record_loop, daemon=True)
                self.record_thread.start()

                logger.info("Audio recording started", feature="audio_engine")
                return True

            except Exception as e:
                logger.error(f"Failed to start recording: {e}", feature="audio_engine")
                self.is_recording = False
                return False

    def stop_recording(self) -> bool:
        """Stop audio recording"""
        with self._lock:
            if not self.is_recording:
                return True

            self.is_recording = False
            self._stop_event.set()

            try:
                if self.audio_record:
                    self.audio_record.stop()
            except Exception as e:
                logger.error(f"Error stopping AudioRecord: {e}", feature="audio_engine")

            if self.record_thread and self.record_thread.is_alive():
                self.record_thread.join(timeout=2.0)

            self.callback = None
            logger.info("Audio recording stopped", feature="audio_engine")
            return True

    def _record_loop(self):
        """Background thread: read audio data and call callback"""
        try:
            chunk_size = self.buffer_size
            buffer = bytearray(chunk_size)

            while self.is_recording and not self._stop_event.is_set():
                try:
                    if self.audio_record:
                        read = self.audio_record.read(buffer, 0, chunk_size)
                        if read > 0 and self.callback:
                            # Copy only the read bytes
                            data = bytes(buffer[:read])
                            self.callback(data)
                except Exception as e:
                    if self.is_recording:
                        logger.error(f"Record loop error: {e}", feature="audio_engine")
                    break

                # Small sleep to prevent CPU spinning
                time.sleep(0.01)

        except Exception as e:
            logger.error(f"Record loop crashed: {e}", feature="audio_engine")
        finally:
            self.is_recording = False

    def release(self):
        """Release AudioRecord resources"""
        self.stop_recording()
        with self._lock:
            if self.audio_record:
                try:
                    self.audio_record.release()
                except Exception:
                    pass
                self.audio_record = None
            logger.info("AudioEngine released", feature="audio_engine")

    def is_active(self) -> bool:
        return self.is_recording


class AudioPlayer:
    """Simple audio playback using Android AudioTrack"""

    def __init__(self):
        self.audio_track = None
        self.is_playing = False
        self.sample_rate = 16000

    def initialize(self) -> bool:
        try:
            from core.android_bridge import IS_ANDROID
            if not IS_ANDROID:
                return True

            from jnius import autoclass
            AudioTrack = autoclass("android.media.AudioTrack")
            AudioFormat = autoclass("android.media.AudioFormat")
            AudioManager = autoclass("android.media.AudioManager")

            buffer_size = AudioTrack.getMinBufferSize(
                self.sample_rate,
                AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT
            )

            self.audio_track = AudioTrack(
                AudioManager.STREAM_MUSIC,
                self.sample_rate,
                AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT,
                buffer_size,
                AudioTrack.MODE_STREAM
            )
            return True
        except Exception as e:
            logger.error(f"AudioPlayer init failed: {e}", feature="audio_engine")
            return False

    def play(self, pcm_data: bytes) -> bool:
        if not self.audio_track:
            if not self.initialize():
                return False

        try:
            self.audio_track.play()
            self.audio_track.write(pcm_data, 0, len(pcm_data))
            self.is_playing = True
            return True
        except Exception as e:
            logger.error(f"AudioPlayer play failed: {e}", feature="audio_engine")
            return False

    def stop(self):
        try:
            if self.audio_track:
                self.audio_track.stop()
                self.audio_track.flush()
        except Exception:
            pass
        self.is_playing = False

    def release(self):
        self.stop()
        if self.audio_track:
            try:
                self.audio_track.release()
            except Exception:
                pass
            self.audio_track = None


# Global instances
audio_engine = AudioEngine()
audio_player = AudioPlayer()