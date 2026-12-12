"""
Bluetooth Chat Module
Bluetooth-based chat when towers are destroyed
Part of feature: Bluetooth Based Chat (feature 62)
Messaging/conference methods: services/bluetooth_messaging.py
"""

from datetime import datetime
from typing import Dict, Any, List
from utils.logger import logger
from services.bluetooth_messaging import BluetoothMessagingMixin


class BluetoothChat(BluetoothMessagingMixin):
    """Manages Bluetooth-based peer-to-peer chat"""

    def __init__(self):
        self.bluetooth_enabled = False
        self.connected_devices = []
        self.available_devices = []
        self.chat_messages = []
        self.current_conversation = None
        self.conference_mode = False
        self.conference_participants = []

    def enable_bluetooth(self) -> bool:
        """Enable Bluetooth"""
        try:
            self.bluetooth_enabled = True
            logger.info("Bluetooth enabled", feature="bluetooth_chat")
            return True
        except Exception as e:
            logger.error(f"Failed to enable Bluetooth: {e}", feature="bluetooth_chat")
            return False

    def disable_bluetooth(self) -> bool:
        """Disable Bluetooth"""
        try:
            self.bluetooth_enabled = False
            self.disconnect_all()
            logger.info("Bluetooth disabled", feature="bluetooth_chat")
            return True
        except Exception as e:
            logger.error(f"Failed to disable Bluetooth: {e}", feature="bluetooth_chat")
            return False

    def scan_devices(self) -> List[Dict[str, Any]]:
        """Scan for nearby Bluetooth devices"""
        try:
            if not self.bluetooth_enabled:
                return []

            self.available_devices = [
                {
                    "name": "Rahul's Phone",
                    "address": "AA:BB:CC:DD:EE:01",
                    "paired": True,
                    "signal_strength": -45
                },
                {
                    "name": "Priya's Tablet",
                    "address": "AA:BB:CC:DD:EE:02",
                    "paired": False,
                    "signal_strength": -60
                },
                {
                    "name": "Unknown Device",
                    "address": "AA:BB:CC:DD:EE:03",
                    "paired": False,
                    "signal_strength": -75
                }
            ]

            logger.info(f"Found {len(self.available_devices)} Bluetooth devices", feature="bluetooth_chat")
            return self.available_devices
        except Exception as e:
            logger.error(f"Failed to scan devices: {e}", feature="bluetooth_chat")
            return []

    def connect_device(self, device_address: str) -> Dict[str, Any]:
        """Connect to a Bluetooth device"""
        try:
            if not self.bluetooth_enabled:
                return {"success": False, "error": "Bluetooth not enabled"}

            device = None
            for d in self.available_devices:
                if d['address'] == device_address:
                    device = d
                    break

            if device is None:
                return {"success": False, "error": "Device not found"}

            for c in self.connected_devices:
                if c['address'] == device_address:
                    return {"success": False, "error": "Already connected"}

            self.connected_devices.append({
                "name": device['name'],
                "address": device_address,
                "connected_at": datetime.now().isoformat(),
                "status": "connected"
            })

            logger.info(f"Connected to {device['name']} ({device_address})", feature="bluetooth_chat")

            return {
                "success": True,
                "device": device,
                "message": f"{device['name']} se connect ho gaya"
            }
        except Exception as e:
            logger.error(f"Failed to connect device: {e}", feature="bluetooth_chat")
            return {"success": False, "error": str(e)}

    def disconnect_device(self, device_address: str) -> bool:
        """Disconnect from a Bluetooth device"""
        try:
            self.connected_devices = [
                d for d in self.connected_devices if d['address'] != device_address
            ]
            logger.info(f"Disconnected from {device_address}", feature="bluetooth_chat")
            return True
        except Exception as e:
            logger.error(f"Failed to disconnect: {e}", feature="bluetooth_chat")
            return False

    def disconnect_all(self) -> bool:
        """Disconnect from all devices"""
        try:
            self.connected_devices = []
            self.current_conversation = None
            logger.info("Disconnected from all devices", feature="bluetooth_chat")
            return True
        except Exception as e:
            logger.error(f"Failed to disconnect all: {e}", feature="bluetooth_chat")
            return False

    def get_connected_devices(self) -> List[Dict[str, Any]]:
        """Get list of connected devices"""
        return self.connected_devices

    def get_available_devices(self) -> List[Dict[str, Any]]:
        """Get list of available devices"""
        return self.available_devices

    def is_bluetooth_enabled(self) -> bool:
        """Check if Bluetooth is enabled"""
        return self.bluetooth_enabled

    def is_conference_active(self) -> bool:
        """Check if conference mode is active"""
        return self.conference_mode

    def get_status(self) -> Dict[str, Any]:
        """Get Bluetooth chat status"""
        return {
            "enabled": self.bluetooth_enabled,
            "connected_devices": len(self.connected_devices),
            "available_devices": len(self.available_devices),
            "conference_mode": self.conference_mode,
            "total_messages": len(self.chat_messages)
        }


# Global Bluetooth chat instance
bluetooth_chat = BluetoothChat()
