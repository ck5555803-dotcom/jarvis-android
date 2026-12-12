"""
Bluetooth Messaging Mixin
Send/receive, conference aur broadcast (bluetooth_chat.py se split).
"""

from datetime import datetime
from typing import Dict, Any, List
from utils.logger import logger


class BluetoothMessagingMixin:
    """Messaging methods BluetoothChat ke liye (self.connected_devices/chat_messages/conference_* expect karta hai)."""

    def send_message(self, device_address: str, message: str) -> Dict[str, Any]:
        """Send message to connected device"""
        try:
            connected = any(d['address'] == device_address for d in self.connected_devices)
            if not connected:
                return {"success": False, "error": "Device not connected"}

            chat_entry = {
                "to": device_address,
                "message": message,
                "direction": "outgoing",
                "timestamp": datetime.now().isoformat(),
                "status": "sent"
            }

            self.chat_messages.append(chat_entry)

            if len(self.chat_messages) > 500:
                self.chat_messages = self.chat_messages[-500:]

            logger.info(f"Sent message to {device_address}: {message[:30]}...", feature="bluetooth_chat")

            return {
                "success": True,
                "message": "Message sent",
                "timestamp": chat_entry['timestamp']
            }
        except Exception as e:
            logger.error(f"Failed to send message: {e}", feature="bluetooth_chat")
            return {"success": False, "error": str(e)}

    def receive_message(self, device_address: str, message: str) -> Dict[str, Any]:
        """Receive message from device"""
        try:
            chat_entry = {
                "from": device_address,
                "message": message,
                "direction": "incoming",
                "timestamp": datetime.now().isoformat(),
                "status": "received"
            }

            self.chat_messages.append(chat_entry)

            if len(self.chat_messages) > 500:
                self.chat_messages = self.chat_messages[-500:]

            logger.info(f"Received message from {device_address}: {message[:30]}...", feature="bluetooth_chat")

            return {
                "success": True,
                "message": chat_entry
            }
        except Exception as e:
            logger.error(f"Failed to receive message: {e}", feature="bluetooth_chat")
            return {"success": False, "error": str(e)}

    def get_messages_with_device(self, device_address: str) -> List[Dict[str, Any]]:
        """Get chat messages with a specific device"""
        return [
            m for m in self.chat_messages
            if m.get('to') == device_address or m.get('from') == device_address
        ]

    def get_all_messages(self) -> List[Dict[str, Any]]:
        """Get all chat messages"""
        return self.chat_messages

    def start_conference(self, device_addresses: List[str]) -> Dict[str, Any]:
        """Start conference chat with multiple devices"""
        try:
            for addr in device_addresses:
                if not any(d['address'] == addr for d in self.connected_devices):
                    return {
                        "success": False,
                        "error": f"Device {addr} not connected"
                    }

            self.conference_mode = True
            self.conference_participants = device_addresses

            logger.info(f"Conference started with {len(device_addresses)} devices", feature="bluetooth_chat")

            return {
                "success": True,
                "participants": device_addresses,
                "message": "Conference mode started"
            }
        except Exception as e:
            logger.error(f"Failed to start conference: {e}", feature="bluetooth_chat")
            return {"success": False, "error": str(e)}

    def stop_conference(self) -> bool:
        """Stop conference mode"""
        try:
            self.conference_mode = False
            self.conference_participants = []
            logger.info("Conference stopped", feature="bluetooth_chat")
            return True
        except Exception as e:
            logger.error(f"Failed to stop conference: {e}", feature="bluetooth_chat")
            return False

    def broadcast_message(self, message: str) -> Dict[str, Any]:
        """Broadcast message to all connected devices (conference)"""
        try:
            if not self.conference_mode:
                return {"success": False, "error": "Conference mode not active"}

            results = []
            for device in self.connected_devices:
                result = self.send_message(device['address'], message)
                results.append({
                    "device": device['name'],
                    "address": device['address'],
                    "success": result.get('success', False)
                })

            return {
                "success": True,
                "results": results,
                "message": f"Broadcast to {len(results)} devices"
            }
        except Exception as e:
            logger.error(f"Failed to broadcast: {e}", feature="bluetooth_chat")
            return {"success": False, "error": str(e)}

    def get_chat_history(self, device_address: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chat history"""
        if device_address:
            messages = self.get_messages_with_device(device_address)
        else:
            messages = self.chat_messages

        return messages[-limit:] if len(messages) > limit else messages

    def clear_chat_history(self) -> bool:
        """Clear all chat history"""
        try:
            self.chat_messages = []
            logger.info("Bluetooth chat history cleared", feature="bluetooth_chat")
            return True
        except Exception as e:
            logger.error(f"Failed to clear chat history: {e}", feature="bluetooth_chat")
            return False
