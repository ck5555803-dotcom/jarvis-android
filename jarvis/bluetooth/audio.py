#!/usr/bin/env python3
"""Bluetooth Audio Routing - SCO/A2DP for headset audio"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class BluetoothAudio:
    """Manage Bluetooth audio routing for headset/earbuds"""
    
    def __init__(self):
        self.audio_manager = None
        self.bt_headset = None
        self.is_bt_audio = False
        
    def init(self) -> bool:
        """Initialize audio manager"""
        try:
            from jnius import autoclass
            Context = autoclass('android.content.Context')
            from android import activity
            self.audio_manager = activity.getSystemService(Context.AUDIO_SERVICE)
            logger.info("Audio manager initialized")
            return True
        except Exception as e:
            logger.error(f"Audio init failed: {e}")
            return False
    
    def route_to_bluetooth(self) -> bool:
        """Route audio to Bluetooth headset"""
        try:
            if self.audio_manager:
                self.audio_manager.setMode(3)  # MODE_IN_COMMUNICATION
                self.audio_manager.startBluetoothSco()
                self.audio_manager.setBluetoothScoOn(True)
                self.is_bt_audio = True
                logger.info("Audio routed to Bluetooth")
                return True
        except Exception as e:
            logger.error(f"BT audio routing failed: {e}")
        return False
    
    def route_to_speaker(self) -> bool:
        """Route audio to phone speaker"""
        try:
            if self.audio_manager:
                self.audio_manager.setBluetoothScoOn(False)
                self.audio_manager.stopBluetoothSco()
                self.audio_manager.setMode(0)  # MODE_NORMAL
                self.is_bt_audio = False
                logger.info("Audio routed to speaker")
                return True
        except Exception as e:
            logger.error(f"Speaker routing failed: {e}")
        return False
    
    def is_bluetooth_connected(self) -> bool:
        """Check if Bluetooth audio device is connected"""
        try:
            if self.audio_manager:
                return self.audio_manager.isBluetoothScoOn() or self.audio_manager.isBluetoothA2dpOn()
        except Exception:
            pass
        return False
    
    def get_audio_route(self) -> str:
        """Get current audio route"""
        if self.is_bt_audio:
            return "Bluetooth"
        return "Speaker"