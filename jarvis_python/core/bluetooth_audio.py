"""
Bluetooth Audio Routing Module
Handles Bluetooth headset/earphone detection and audio routing.
Falls back to phone speaker/mic when BT not connected.
"""

import time
from typing import Callable, Optional, List, Dict
from utils.logger import logger
from core.android_bridge import IS_ANDROID, get_context


class BluetoothAudioManager:
    """Manages Bluetooth audio connections and routing"""

    def __init__(self):
        self.is_connected = False
        self.connected_device: Optional[Dict] = None
        self.available_devices: List[Dict] = []
        self._callback: Optional[Callable[[bool, Optional[Dict]], None]] = None
        self._monitor_thread = None
        self._stop_monitoring = False
        self._sco_connected = False

    def initialize(self) -> bool:
        """Initialize Bluetooth manager"""
        try:
            if not IS_ANDROID:
                logger.info("BluetoothAudioManager: Not on Android, using stub", feature="bluetooth_audio")
                return True

            from jnius import autoclass
            self.BluetoothAdapter = autoclass("android.bluetooth.BluetoothAdapter")
            self.BluetoothHeadset = autoclass("android.bluetooth.BluetoothHeadset")
            self.BluetoothProfile = autoclass("android.bluetooth.BluetoothProfile")
            self.AudioManager = autoclass("android.media.AudioManager")
            self.BluetoothDevice = autoclass("android.bluetooth.BluetoothDevice")
            self.Intent = autoclass("android.content.Intent")
            self.IntentFilter = autoclass("android.content.IntentFilter")

            logger.info("BluetoothAudioManager initialized", feature="bluetooth_audio")
            return True

        except Exception as e:
            logger.error(f"BluetoothAudioManager init failed: {e}", feature="bluetooth_audio")
            return False

    def start_monitoring(self, callback: Callable[[bool, Optional[Dict]], None]) -> bool:
        """Start monitoring Bluetooth connection state"""
        if not IS_ANDROID:
            return True

        try:
            self._callback = callback
            self._stop_monitoring = False

            # Register broadcast receivers
            ctx = get_context()
            filter = self.IntentFilter()
            filter.addAction(self.BluetoothDevice.ACTION_ACL_CONNECTED)
            filter.addAction(self.BluetoothDevice.ACTION_ACL_DISCONNECTED)
            filter.addAction(self.AudioManager.ACTION_SCO_AUDIO_STATE_UPDATED)
            filter.addAction(self.BluetoothAdapter.ACTION_STATE_CHANGED)

            # We can't easily register a BroadcastReceiver from Python
            # So we'll poll instead
            self._monitor_thread = threading.Thread(target=self._poll_loop, daemon=True)
            self._monitor_thread.start()

            # Initial check
            self._check_connection()

            logger.info("Bluetooth monitoring started", feature="bluetooth_audio")
            return True

        except Exception as e:
            logger.error(f"Start BT monitoring failed: {e}", feature="bluetooth_audio")
            return False

    def stop_monitoring(self):
        """Stop monitoring"""
        self._stop_monitoring = True
        if self._monitor_thread and self._monitor_thread.is_alive():
            self._monitor_thread.join(timeout=2.0)
        logger.info("Bluetooth monitoring stopped", feature="bluetooth_audio")

    def _poll_loop(self):
        """Poll for Bluetooth connection changes"""
        import threading
        last_state = None

        while not self._stop_monitoring:
            try:
                current_state = self._check_connection()
                if current_state != last_state:
                    last_state = current_state
                    if self._callback:
                        self._callback(self.is_connected, self.connected_device)
                time.sleep(2.0)  # Check every 2 seconds
            except Exception as e:
                logger.error(f"BT poll error: {e}", feature="bluetooth_audio")
                time.sleep(5.0)

    def _check_connection(self) -> bool:
        """Check current Bluetooth headset connection"""
        try:
            if not IS_ANDROID:
                return False

            adapter = self.BluetoothAdapter.getDefaultAdapter()
            if not adapter or not adapter.isEnabled():
                self.is_connected = False
                self.connected_device = None
                return False

            # Check for connected headset profile
            manager = get_context().getSystemService("bluetooth")
            if manager:
                connected_devices = manager.getConnectedDevices(self.BluetoothProfile.HEADSET)
                if connected_devices and connected_devices.size() > 0:
                    device = connected_devices.get(0)
                    self.is_connected = True
                    self.connected_device = {
                        "name": device.getName(),
                        "address": device.getAddress(),
                        "type": "headset"
                    }
                    return True

            # Also check A2DP (media audio)
            connected_a2dp = manager.getConnectedDevices(self.BluetoothProfile.A2DP)
            if connected_a2dp and connected_a2dp.size() > 0:
                device = connected_a2dp.get(0)
                self.is_connected = True
                self.connected_device = {
                    "name": device.getName(),
                    "address": device.getAddress(),
                    "type": "a2dp"
                }
                return True

            self.is_connected = False
            self.connected_device = None
            return False

        except Exception as e:
            logger.error(f"BT connection check failed: {e}", feature="bluetooth_audio")
            self.is_connected = False
            return False

    def start_sco_audio(self) -> bool:
        """Start SCO audio connection for voice (call quality)"""
        try:
            if not IS_ANDROID or not self.is_connected:
                return False

            audio_manager = get_context().getSystemService("audio")
            if audio_manager:
                audio_manager.startBluetoothSco()
                audio_manager.setBluetoothScoOn(True)
                self._sco_connected = True
                logger.info("SCO audio started", feature="bluetooth_audio")
                return True
            return False

        except Exception as e:
            logger.error(f"Start SCO failed: {e}", feature="bluetooth_audio")
            return False

    def stop_sco_audio(self) -> bool:
        """Stop SCO audio connection"""
        try:
            if not IS_ANDROID:
                return True

            audio_manager = get_context().getSystemService("audio")
            if audio_manager:
                audio_manager.stopBluetoothSco()
                audio_manager.setBluetoothScoOn(False)
                self._sco_connected = False
                logger.info("SCO audio stopped", feature="bluetooth_audio")
                return True
            return False

        except Exception as e:
            logger.error(f"Stop SCO failed: {e}", feature="bluetooth_audio")
            return False

    def set_audio_route(self, use_bluetooth: bool = True) -> bool:
        """Route audio to Bluetooth or phone speaker/mic"""
        try:
            if not IS_ANDROID:
                return True

            audio_manager = get_context().getSystemService("audio")

            if use_bluetooth and self.is_connected:
                # Route to Bluetooth
                audio_manager.setMode(self.AudioManager.MODE_IN_COMMUNICATION)
                self.start_sco_audio()
                logger.info("Audio routed to Bluetooth", feature="bluetooth_audio")
            else:
                # Route to phone
                audio_manager.setMode(self.AudioManager.MODE_NORMAL)
                self.stop_sco_audio()
                logger.info("Audio routed to phone speaker/mic", feature="bluetooth_audio")

            return True

        except Exception as e:
            logger.error(f"Set audio route failed: {e}", feature="bluetooth_audio")
            return False

    def get_connected_device(self) -> Optional[Dict]:
        """Get currently connected device info"""
        return self.connected_device

    def scan_for_devices(self) -> List[Dict]:
        """Scan for available Bluetooth devices"""
        try:
            if not IS_ANDROID:
                return []

            adapter = self.BluetoothAdapter.getDefaultAdapter()
            if not adapter or not adapter.isEnabled():
                return []

            # Get bonded (paired) devices
            bonded = adapter.getBondedDevices()
            devices = []

            if bonded:
                for device in bonded.toArray():
                    devices.append({
                        "name": device.getName(),
                        "address": device.getAddress(),
                        "bonded": True,
                        "type": self._get_device_type(device)
                    })

            self.available_devices = devices
            return devices

        except Exception as e:
            logger.error(f"BT scan failed: {e}", feature="bluetooth_audio")
            return []

    def _get_device_type(self, device) -> str:
        """Get device type/class"""
        try:
            device_class = device.getBluetoothClass()
            if device_class:
                major_class = device_class.getMajorDeviceClass()
                # Major class constants
                if major_class == 0x400:  # AUDIO_VIDEO
                    return "headset"
                elif major_class == 0x200:  # PHONE
                    return "phone"
                elif major_class == 0x100:  # COMPUTER
                    return "computer"
        except Exception:
            pass
        return "unknown"

    def is_sco_connected(self) -> bool:
        return self._sco_connected

    def get_status(self) -> Dict:
        return {
            "bluetooth_enabled": self._is_bluetooth_enabled(),
            "headset_connected": self.is_connected,
            "sco_connected": self._sco_connected,
            "device": self.connected_device,
            "available_devices": self.available_devices
        }

    def _is_bluetooth_enabled(self) -> bool:
        try:
            if not IS_ANDROID:
                return False
            adapter = self.BluetoothAdapter.getDefaultAdapter()
            return adapter is not None and adapter.isEnabled()
        except Exception:
            return False


# Global instance
bluetooth_audio_manager = BluetoothAudioManager()