"""
Core Module
Jarvis core AI assistant
"""

from .jarvis import Jarvis, jarvis
from .audio_handler import AudioHandler, audio_handler
from .speech_recognition import SpeechRecognition, speech_recognition
from .text_to_speech import TextToSpeech, tts
from .audio_engine import AudioEngine, AudioPlayer, audio_engine, audio_player
from .wake_word_detector import WakeWordDetector, wake_word_detector
from .aec import BargeInDetector, AECManager, barge_in_detector, aec_manager
from .bluetooth_audio import BluetoothAudioManager, bluetooth_audio_manager
from .android_voice import (
    SPEECH_IDLE, SPEECH_LISTENING, SPEECH_DONE, SPEECH_ERROR,
    speech_start, speech_state, speech_poll, speech_cancel,
    start_bg_service, stop_bg_service, bg_service_running
)

__all__ = [
    'Jarvis', 'jarvis',
    'AudioHandler', 'audio_handler',
    'SpeechRecognition', 'speech_recognition',
    'TextToSpeech', 'tts',
    'AudioEngine', 'AudioPlayer', 'audio_engine', 'audio_player',
    'WakeWordDetector', 'wake_word_detector',
    'BargeInDetector', 'AECManager', 'barge_in_detector', 'aec_manager',
    'BluetoothAudioManager', 'bluetooth_audio_manager',
    'SPEECH_IDLE', 'SPEECH_LISTENING', 'SPEECH_DONE', 'SPEECH_ERROR',
    'speech_start', 'speech_state', 'speech_poll', 'speech_cancel',
    'start_bg_service', 'stop_bg_service', 'bg_service_running'
]