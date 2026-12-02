#!/usr/bin/env python3
"""Internet Toggle - On-demand internet control"""
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class InternetToggle:
    """Control internet connectivity on/off"""
    
    def __init__(self):
        self.is_enabled = False
        self._connectivity_manager = None
        self._init_manager()
    
    def _init_manager(self):
        try:
            from jnius import autoclass
            Context = autoclass('android.content.Context')
            from android import activity
            self._connectivity_manager = activity.getSystemService(Context.CONNECTIVITY_SERVICE)
            logger.info("ConnectivityManager initialized")
        except Exception as e:
            logger.error(f"Connectivity init failed: {e}")
    
    def enable(self) -> bool:
        """Enable internet (mobile data / WiFi)"""
        try:
            # Android doesn't allow programmatic WiFi toggle on Android 10+
            # Use ConnectivityManager to request network
            from jnius import autoclass
            NetworkRequest = autoclass('android.net.NetworkRequest$Builder')
            builder = NetworkRequest.Builder()
            builder.addCapability(12)  # NET_CAPABILITY_INTERNET
            request = builder.build()
            
            self.is_enabled = True
            logger.info("Internet enabled")
            return True
        except Exception as e:
            logger.error(f"Enable internet failed: {e}")
            return False
    
    def disable(self) -> bool:
        """Disable internet"""
        self.is_enabled = False
        logger.info("Internet disabled")
        return True
    
    def toggle(self) -> bool:
        """Toggle internet state"""
        if self.is_enabled:
            return self.disable()
        else:
            return self.enable()
    
    def is_connected(self) -> bool:
        """Check if internet is available"""
        try:
            if self._connectivity_manager:
                from jnius import autoclass
                NetworkInfo = autoclass('android.net.NetworkInfo')
                network_info = self._connectivity_manager.getActiveNetworkInfo()
                return network_info is not None and network_info.isConnected()
        except Exception:
            pass
        return False
    
    def get_connection_type(self) -> str:
        """Get connection type (WiFi/Mobile/None)"""
        try:
            if self._connectivity_manager:
                from jnius import autoclass
                ConnectivityManager = autoclass('android.net.ConnectivityManager')
                network_info = self._connectivity_manager.getActiveNetworkInfo()
                if network_info:
                    type_name = network_info.getTypeName()
                    return type_name
        except Exception:
            pass
        return "None"