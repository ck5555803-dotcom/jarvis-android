#!/usr/bin/env python3
"""Voice Activity Detection using WebRTC VAD"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class WebRTCVAD:
    """WebRTC VAD for voice activity detection"""
    
    def __init__(self, aggressiveness: int = 2, sample_rate: int = 16000):
        self.aggressiveness = aggressiveness  # 0-3 (0=least, 3=most aggressive)
        self.sample_rate = sample_rate
        self.vad = None
        self._init_vad()
    
    def _init_vad(self):
        try:
            import webrtcvad
            self.vad = webrtcvad.Vad(self.aggressiveness)
            logger.info(f"WebRTC VAD initialized (aggressiveness={self.aggressiveness})")
        except ImportError:
            logger.warning("webrtcvad not available, using energy-based VAD")
            self.vad = None
        except Exception as e:
            logger.error(f"VAD init failed: {e}")
            self.vad = None
    
    def is_speech(self, audio_data: bytes, frame_duration_ms: int = 30) -> bool:
        """Check if audio frame contains speech"""
        if self.vad:
            try:
                return self.vad.is_speech(audio_data, self.sample_rate)
            except Exception as e:
                logger.error(f"VAD error: {e}")
                return self._energy_vad(audio_data)
        else:
            return self._energy_vad(audio_data)
    
    def _energy_vad(self, audio_data: bytes) -> bool:
        """Fallback energy-based VAD"""
        import numpy as np
        try:
            audio = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
            if len(audio) == 0:
                return False
            rms = np.sqrt(np.mean(audio ** 2)) / 32768.0
            return rms > 0.01
        except Exception:
            return False
    
    def process_stream(self, audio_data: bytes, frame_size_ms: int = 30) -> list:
        """Process audio stream and return list of (is_speech, frame) tuples"""
        frame_size = int(self.sample_rate * frame_size_ms / 1000) * 2  # 2 bytes per sample
        frames = []
        for i in range(0, len(audio_data), frame_size):
            frame = audio_data[i:i + frame_size]
            if len(frame) == frame_size:
                frames.append((self.is_speech(frame, frame_size_ms), frame))
        return frames