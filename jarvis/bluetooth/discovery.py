#!/usr/bin/env python3
"""Bluetooth Device Discovery - Scan and list nearby devices"""
import logging
from typing import List, Dict, Callable, Optional

logger = logging.getLogger(__name__)


class BluetoothDiscovery:
    """Bluetooth device discovery and management"""
    
    def __init__(self):
        self.adapter = None
        self.is_scanning = False
        self.discovered_devices = []
        self._on_device_found = None
        
    def init(self) -> bool:
        """Initialize Bluetooth adapter"""
        try:
            from jnius import autoclass
            BluetoothAdapter = autoclass('android.bluetooth.BluetoothAdapter')
            self.adapter = BluetoothAdapter.getDefaultAdapter()
            if not self.adapter:
                logger.error("Bluetooth not supported")
                return False
            logger.info("Bluetooth adapter initialized")
            return True
        except Exception as e:
            logger.error(f"Bluetooth init failed: {e}")
            return False
    
    def is_enabled(self) -> bool:
        return self.adapter is not None and self.adapter.isEnabled()
    
    def enable(self) -> bool:
        """Enable Bluetooth"""
        try:
            if self.adapter and not self.adapter.isEnabled():
                self.adapter.enable()
                logger.info("Bluetooth enabled")
                return True
            return self.adapter is not None and self.adapter.isEnabled()
        except Exception as e:
            logger.error(f"Failed to enable Bluetooth: {e}")
            return False
    
    def start_discovery(self, callback: Callable):
        """Start scanning for devices"""
        self._on_device_found = callback
        self.discovered_devices = []
        self.is_scanning = True
        
        try:
            # Register broadcast receiver for device found
            from jnius import autoclass
            IntentFilter = autoclass('android.content.IntentFilter')
            filter = IntentFilter()
            filter.addAction("android.bluetooth.device.action.FOUND")
            filter.addAction("android.bluetooth.adapter.action.DISCOVERY_FINISHED")
            
            logger.info("Bluetooth discovery started")
            self.adapter.startDiscovery()
            return True
        except Exception as e:
            logger.error(f"Discovery failed: {e}")
            self.is_scanning = False
            return False
    
    def stop_discovery(self):
        """Stop scanning"""
        if self.adapter:
            self.adapter.cancelDiscovery()
        self.is_scanning = False
        logger.info("Bluetooth discovery stopped")
    
    def get_paired_devices(self) -> List[Dict]:
        """Get list of paired devices"""
        devices = []
        try:
            if self.adapter:
                paired = self.adapter.getBondedDevices()
                for d in paired:
                    devices.append({
                        'name': d.getName(),
                        'address': d.getAddress(),
                        'paired': True
                    })
        except Exception as e:
            logger.error(f"Failed to get paired devices: {e}")
        return devices
    
    def get_device_name(self) -> str:
        """Get this device's Bluetooth name"""
        try:
            if self.adapter:
                return self.adapter.getName() or "Unknown Device"
        except Exception:
            pass
        return "Jarvis Device"
    
    def set_device_name(self, name: str) -> bool:
        """Set this device's Bluetooth name"""
        try:
            if self.adapter:
                return self.adapter.setName(name)
        except Exception as e:
            logger.error(f"Failed to set name: {e}")
        return False