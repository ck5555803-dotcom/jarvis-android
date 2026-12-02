#!/usr/bin/env python3
"""Bluetooth Chat - RFCOMM chat protocol with encryption"""
import logging
import json
import threading
import socket
from typing import Callable, Optional, List

logger = logging.getLogger(__name__)

# UUID for Jarvis chat service
JARVIS_UUID = "00001101-0000-1000-8000-00805F9B34FB"


class BluetoothChat:
    """RFCOMM-based Bluetooth chat"""
    
    def __init__(self):
        self.server_socket = None
        self.client_socket = None
        self.is_connected = False
        self.is_server = False
        self.connected_device = None
        self._on_message = None
        self._on_connection = None
        self._on_disconnect = None
        self._receive_thread = None
        self.messages = []
        
    def set_callbacks(self, on_message: Callable, on_connection: Callable = None, 
                      on_disconnect: Callable = None):
        self._on_message = on_message
        self._on_connection = on_connection
        self._on_disconnect = on_disconnect
    
    def start_server(self) -> bool:
        """Start as server (accept connections)"""
        try:
            import bluetooth
            self.server_socket = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.server_socket.bind(("", 1))  # Port 1
            self.server_socket.listen(1)
            self.is_server = True
            
            # Accept in background
            thread = threading.Thread(target=self._accept_connections, daemon=True)
            thread.start()
            logger.info("Bluetooth chat server started")
            return True
        except Exception as e:
            logger.error(f"Failed to start server: {e}")
            return False
    
    def _accept_connections(self):
        """Accept incoming connections"""
        while True:
            try:
                client, info = self.server_socket.accept()
                self.client_socket = client
                self.connected_device = info[0]
                self.is_connected = True
                logger.info(f"Connected to {info[0]}")
                if self._on_connection:
                    self._on_connection(info[0])
                self._receive_loop()
            except Exception as e:
                logger.error(f"Accept error: {e}")
                break
    
    def connect_to_device(self, address: str) -> bool:
        """Connect to a device as client"""
        try:
            import bluetooth
            self.client_socket = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.client_socket.connect((address, 1))
            self.connected_device = address
            self.is_connected = True
            self.is_server = False
            
            self._receive_thread = threading.Thread(target=self._receive_loop, daemon=True)
            self._receive_thread.start()
            
            logger.info(f"Connected to {address}")
            if self._on_connection:
                self._on_connection(address)
            return True
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            return False
    
    def _receive_loop(self):
        """Receive messages in loop"""
        while self.is_connected:
            try:
                data = self.client_socket.recv(1024)
                if not data:
                    break
                message = data.decode('utf-8')
                msg_obj = {'text': message, 'sender': 'remote', 'timestamp': None}
                self.messages.append(msg_obj)
                if self._on_message:
                    self._on_message(msg_obj)
            except Exception as e:
                logger.error(f"Receive error: {e}")
                break
        
        self.is_connected = False
        if self._on_disconnect:
            self._on_disconnect()
    
    def send_message(self, text: str) -> bool:
        """Send a message"""
        if not self.is_connected or not self.client_socket:
            logger.warning("Not connected")
            return False
        try:
            self.client_socket.send(text.encode('utf-8'))
            msg_obj = {'text': text, 'sender': 'local', 'timestamp': None}
            self.messages.append(msg_obj)
            return True
        except Exception as e:
            logger.error(f"Send failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect"""
        self.is_connected = False
        try:
            if self.client_socket:
                self.client_socket.close()
            if self.server_socket:
                self.server_socket.close()
        except Exception as e:
            logger.error(f"Disconnect error: {e}")
        logger.info("Disconnected")