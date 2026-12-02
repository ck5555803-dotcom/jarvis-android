#!/usr/bin/env python3
"""Bluetooth Mesh - Conference relay for multi-device chat"""
import logging
import threading
from typing import List, Dict, Callable, Set

logger = logging.getLogger(__name__)


class BluetoothMesh:
    """Multi-peer Bluetooth mesh for conference chat"""
    
    def __init__(self):
        self.peers: Dict[str, 'BluetoothChat'] = {}
        self.peer_addresses: Set[str] = set()
        self.is_host = False
        self._on_message = None
        self._on_peer_join = None
        self._on_peer_leave = None
        
    def set_callbacks(self, on_message: Callable, on_peer_join: Callable = None,
                      on_peer_leave: Callable = None):
        self._on_message = on_message
        self._on_peer_join = on_peer_join
        self._on_peer_leave = on_peer_leave
    
    def add_peer(self, address: str, chat: 'BluetoothChat') -> bool:
        """Add a peer to the mesh"""
        if address in self.peer_addresses:
            return False
        
        self.peer_addresses.add(address)
        self.peers[address] = chat
        
        chat.set_callbacks(
            on_message=lambda msg, addr=address: self._handle_peer_message(addr, msg),
            on_connection=lambda addr=address: self._handle_peer_join(addr),
            on_disconnect=lambda addr=address: self._handle_peer_leave(addr)
        )
        
        logger.info(f"Peer added: {address}")
        if self._on_peer_join:
            self._on_peer_join(address)
        return True
    
    def remove_peer(self, address: str):
        """Remove a peer from mesh"""
        if address in self.peers:
            self.peers[address].disconnect()
            del self.peers[address]
            self.peer_addresses.discard(address)
            logger.info(f"Peer removed: {address}")
            if self._on_peer_leave:
                self._on_peer_leave(address)
    
    def broadcast(self, message: str, sender_address: str = None) -> int:
        """Broadcast message to all peers except sender"""
        sent_count = 0
        for addr, chat in self.peers.items():
            if addr != sender_address:
                if chat.send_message(message):
                    sent_count += 1
        logger.info(f"Broadcast to {sent_count} peers")
        return sent_count
    
    def send_to_peer(self, address: str, message: str) -> bool:
        """Send message to specific peer"""
        if address in self.peers:
            return self.peers[address].send_message(message)
        return False
    
    def _handle_peer_message(self, address: str, msg: dict):
        """Handle incoming message from a peer"""
        text = msg.get('text', '')
        # Relay to other peers (conference)
        self.broadcast(f"[{address[:8]}] {text}", sender_address=address)
        
        if self._on_message:
            self._on_message({'text': text, 'sender': address, 'relay': True})
    
    def _handle_peer_join(self, address: str):
        logger.info(f"Peer joined mesh: {address}")
        if self._on_peer_join:
            self._on_peer_join(address)
    
    def _handle_peer_leave(self, address: str):
        self.remove_peer(address)
    
    def get_peer_count(self) -> int:
        return len(self.peers)
    
    def get_peer_list(self) -> List[str]:
        return list(self.peer_addresses)
    
    def disconnect_all(self):
        """Disconnect all peers"""
        for addr in list(self.peer_addresses):
            self.remove_peer(addr)
        logger.info("All peers disconnected")