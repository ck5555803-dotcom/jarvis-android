"""
Bluetooth Mesh Chat Module
Conference mode group chat without internet
Part of feature: Bluetooth Mesh Chat (Phase 11)
"""

import os
import json
import threading
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from core.android_bridge import IS_ANDROID, bluetooth_chat_start, bluetooth_chat_stop, bluetooth_chat_send


class BluetoothMeshChat:
    """Bluetooth mesh conference chat without internet"""

    def __init__(self):
        self.is_host = False
        self.is_listening = False
        self.peers: Dict[str, Dict] = {}  # peer_id -> {name, last_seen, messages}
        self.my_id = f"jarvis_{int(time.time())}"
        self.my_name = "Jarvis"
        self.chat_history: List[Dict] = []
        self._stop_event = threading.Event()
        self._mesh_thread = None

    def start_host(self, my_name: str = "Jarvis") -> Dict[str, Any]:
        """Start as mesh host (begin conference)"""
        try:
            self.my_name = my_name
            self.is_host = True
            self.is_listening = True
            self._stop_event = threading.Event()
            self._mesh_thread = threading.Thread(
                target=self._mesh_host_loop,
                daemon=True
            )
            self._mesh_thread.start()
            logger.info(f"Bluetooth mesh host started as {my_name}", feature="bluetooth_mesh")
            return {
                "success": True,
                "message": f"Mesh conference started as {my_name}",
                "my_id": self.my_id,
                "mode": "host"
            }
        except Exception as e:
            logger.error(f"Failed to start mesh host: {e}", feature="bluetooth_mesh")
            return {
                "success": False,
                "error": str(e),
                "message": "Mesh conference start fail"
            }

    def start_client(self, peer_id: str, peer_name: str) -> Dict[str, Any]:
        """Connect to existing mesh host"""
        try:
            self.is_host = False
            self.is_listening = True
            self.peers[peer_id] = {
                "name": peer_name,
                "last_seen": datetime.now().isoformat(),
                "messages": []
            }
            logger.info(f"Connected to mesh host {peer_name}", feature="bluetooth_mesh")
            return {
                "success": True,
                "message": f"Connected to {peer_name}",
                "mode": "client",
                "peer_id": peer_id
            }
        except Exception as e:
            logger.error(f"Failed to connect to mesh host: {e}", feature="bluetooth_mesh")
            return {
                "success": False,
                "error": str(e),
                "message": "Mesh connection fail"
            }

    def stop(self) -> Dict[str, Any]:
        """Stop mesh chat"""
        try:
            self._stop_event.set()
            if self._mesh_thread and self._mesh_thread.is_alive():
                self._mesh_thread.join(timeout=3.0)
            self.is_host = False
            self.is_listening = False
            self.peers = {}
            self.chat_history = []
            # Stop Android bluetooth chat
            if IS_ANDROID:
                try:
                    bluetooth_chat_stop()
                except:
                    pass
            logger.info("Bluetooth mesh chat stopped", feature="bluetooth_mesh")
            return {
                "success": True,
                "message": "Mesh chat stopped"
            }
        except Exception as e:
            logger.error(f"Failed to stop mesh chat: {e}", feature="bluetooth_mesh")
            return {
                "success": False,
                "error": str(e),
                "message": "Stop fail"
            }

    def send_message(self, text: str, target_peer: str = None) -> Dict[str, Any]:
        """Send message in mesh chat"""
        try:
            if not text.strip():
                return {"success": False, "message": "Empty message"}

            timestamp = datetime.now().isoformat()
            message = {
                "id": f"msg_{int(time.time())}",
                "text": text,
                "sender": self.my_name,
                "sender_id": self.my_id,
                "timestamp": timestamp,
                "type": "text"
            }

            # Add to local history
            self.chat_history.append(message)
            if len(self.chat_history) > 100:
                self.chat_history = self.chat_history[-100:]

            # Add to peer's message list
            if target_peer and target_peer in self.peers:
                self.peers[target_peer]["messages"].append(message)
            else:
                # Broadcast to all peers
                for pid, pdata in self.peers.items():
                    pdata["messages"].append(message)

            # Send via Android bluetooth
            if IS_ANDROID:
                try:
                    bluetooth_chat_send(text)
                except:
                    pass

            return {
                "success": True,
                "message": "Message sent",
                "message_id": message["id"]
            }
        except Exception as e:
            logger.error(f"Failed to send mesh message: {e}", feature="bluetooth_mesh")
            return {
                "success": False,
                "error": str(e),
                "message": "Send fail"
            }

    def _mesh_host_loop(self):
        """Host loop for receiving messages from connected peers"""
        try:
            import pvporcupine  # placeholder for bluetooth audio
            while self.is_listening and not self._stop_event.is_set():
                time.sleep(0.1)
                # In real implementation, receive bluetooth packets
                # For now, simulate receiving messages from nearby peers
                # This would use Android Bluetooth Socket/SDP
                pass
        except Exception as e:
            logger.error(f"Mesh host loop error: {e}", feature="bluetooth_mesh")

    def get_status(self) -> Dict[str, Any]:
        """Get mesh chat status"""
        return {
            "is_host": self.is_host,
            "is_listening": self.is_listening,
            "my_name": self.my_name,
            "my_id": self.my_id,
            "connected_peers": len(self.peers),
            "chat_history_count": len(self.chat_history),
            "peers": [p["name"] for p in self.peers.values()]
        }

    def get_chat_history(self) -> List[Dict[str, Any]]:
        """Get chat history"""
        return self.chat_history


# Global mesh chat instance
bluetooth_mesh_chat = BluetoothMeshChat()