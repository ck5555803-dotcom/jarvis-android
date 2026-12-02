#!/usr/bin/env python3
"""Acoustic Echo Cancellation + Noise Suppression + Smart Barge-In"""
import logging
import numpy as np
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class AECProcessor:
    """Android AcousticEchoCanceler + NoiseSuppressor wrapper"""
    
    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate
        self.aec = None
        self.noise_suppressor = None
        self.is_enabled = False
        self.reference_buffer = []
        
    def enable(self, audio_session_id: int = 0) -> bool:
        """Enable AEC and NoiseSuppressor"""
        try:
            from jnius import autoclass
            AcousticEchoCanceler = autoclass('android.media.audiofx.AcousticEchoCanceler')
            NoiseSuppressor = autoclass('android.media.audiofx.NoiseSuppressor')
            
            if AcousticEchoCanceler.isAvailable():
                self.aec = AcousticEchoCanceler.create(audio_session_id)
                if self.aec:
                    self.aec.setEnabled(True)
                    logger.info("AEC enabled")
            
            if NoiseSuppressor.isAvailable():
                self.noise_suppressor = NoiseSuppressor.create(audio_session_id)
                if self.noise_suppressor:
                    self.noise_suppressor.setEnabled(True)
                    logger.info("NoiseSuppressor enabled")
            
            self.is_enabled = True
            return True
        except Exception as e:
            logger.error(f"AEC enable failed: {e}")
            return False
    
    def disable(self):
        """Disable AEC and NoiseSuppressor"""
        if self.aec:
            self.aec.setEnabled(False)
            self.aec.release()
            self.aec = None
        if self.noise_suppressor:
            self.noise_suppressor.setEnabled(False)
            self.noise_suppressor.release()
            self.noise_suppressor = None
        self.is_enabled = False
        logger.info("AEC disabled")
    
    def add_reference(self, audio_data: bytes):
        """Add TTS output as reference signal for AEC"""
        self.reference_buffer.append(audio_data)
        # Keep last 1 second of reference
        max_refs = self.sample_rate * 2  # 2 bytes per sample
        total = sum(len(r) for r in self.reference_buffer)
        while total > max_refs and len(self.reference_buffer) > 1:
            removed = self.reference_buffer.pop(0)
            total -= len(removed)
    
    def process_mic(self, mic_data: bytes) -> bytes:
        """Process microphone input through AEC (software fallback)"""
        if not self.is_enabled:
            return mic_data
        
        # Software AEC fallback using simple spectral subtraction
        try:
            mic = np.frombuffer(mic_data, dtype=np.int16).astype(np.float32)
            
            # Get reference signal
            ref = b''.join(self.reference_buffer[-5:]) if self.reference_buffer else b''
            if ref:
                ref_audio = np.frombuffer(ref, dtype=np.int16).astype(np.float32)
                # Simple echo cancellation: subtract scaled reference
                min_len = min(len(mic), len(ref_audio))
                echo_estimate = ref_audio[:min_len] * 0.5  # Scale factor
                mic[:min_len] -= echo_estimate
                mic = np.clip(mic, -32768, 32767).astype(np.int16)
                return mic.tobytes()
            return mic_data
        except Exception as e:
            logger.error(f"AEC process error: {e}")
            return mic_data


class BargeInDetector:
    """Smart Barge-In: Detect user speech during TTS and interrupt"""
    
    def __init__(self, rms_threshold: float = 0.02, min_duration_ms: int = 200):
        self.rms_threshold = rms_threshold
        self.min_duration_ms = min_duration_ms
        self.is_tts_playing = False
        self.consecutive_speech_frames = 0
        self._on_barge_in = None
        
    def set_tts_playing(self, playing: bool):
        self.is_tts_playing = playing
        self.consecutive_speech_frames = 0
    
    def set_callback(self, callback: Callable):
        self._on_barge_in = callback
    
    def process_frame(self, audio_data: bytes) -> bool:
        """Process audio frame, return True if barge-in detected"""
        if not self.is_tts_playing:
            return False
        
        try:
            audio = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
            if len(audio) == 0:
                return False
            
            # Calculate RMS
            rms = np.sqrt(np.mean(audio ** 2)) / 32768.0
            
            # Voice activity detection
            if rms > self.rms_threshold:
                self.consecutive_speech_frames += 1
                # Check if speech sustained for min duration
                frame_duration_ms = len(audio) / 16000 * 1000
                required_frames = max(1, int(self.min_duration_ms / frame_duration_ms))
                
                if self.consecutive_speech_frames >= required_frames:
                    logger.info("Barge-in detected!")
                    if self._on_barge_in:
                        self._on_barge_in()
                    return True
            else:
                self.consecutive_speech_frames = max(0, self.consecutive_speech_frames - 1)
            
            return False
        except Exception as e:
            logger.error(f"Barge-in detection error: {e}")
            return False