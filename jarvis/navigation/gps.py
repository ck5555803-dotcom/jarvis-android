#!/usr/bin/env python3
"""Offline GPS - LocationManager with GPS_PROVIDER (no network)"""
import logging
from typing import Optional, Tuple, Callable

logger = logging.getLogger(__name__)


class OfflineGPS:
    """Offline GPS using Android LocationManager (GPS_PROVIDER only)"""
    
    def __init__(self):
        self.location_manager = None
        self.is_tracking = False
        self.current_location = None
        self._callback = None
        self._listener = None
        
    def init(self) -> bool:
        """Initialize GPS"""
        try:
            from jnius import autoclass
            Context = autoclass('android.content.Context')
            from android import activity
            self.location_manager = activity.getSystemService(Context.LOCATION_SERVICE)
            logger.info("GPS initialized")
            return True
        except Exception as e:
            logger.error(f"GPS init failed: {e}")
            return False
    
    def start_tracking(self, callback: Callable):
        """Start GPS tracking"""
        self._callback = callback
        try:
            from jnius import autoclass
            LocationManager = autoclass('android.location.LocationManager')
            LocationListener = autoclass('android.location.LocationListener')
            
            if not self.location_manager.isProviderEnabled(LocationManager.GPS_PROVIDER):
                logger.warning("GPS provider not enabled")
                return False
            
            # Create location listener
            class Listener(LocationListener):
                def onLocationChanged(self, location):
                    self.outer.current_location = (location.getLatitude(), location.getLongitude())
                    if self.outer._callback:
                        self.outer._callback(self.outer.current_location)
                def onProviderDisabled(self, provider):
                    logger.warning(f"Provider disabled: {provider}")
                def onProviderEnabled(self, provider):
                    logger.info(f"Provider enabled: {provider}")
                def onStatusChanged(self, provider, status, extras):
                    pass
            
            listener = Listener()
            listener.outer = self
            self._listener = listener
            
            self.location_manager.requestLocationUpdates(
                LocationManager.GPS_PROVIDER,
                5000,  # 5 seconds
                10,    # 10 meters
                listener
            )
            self.is_tracking = True
            logger.info("GPS tracking started")
            return True
        except Exception as e:
            logger.error(f"GPS tracking failed: {e}")
            return False
    
    def stop_tracking(self):
        """Stop GPS tracking"""
        if self._listener and self.location_manager:
            try:
                self.location_manager.removeUpdates(self._listener)
            except Exception as e:
                logger.error(f"Failed to stop GPS: {e}")
        self.is_tracking = False
        logger.info("GPS tracking stopped")
    
    def get_last_known_location(self) -> Optional[Tuple[float, float]]:
        """Get last known GPS location"""
        try:
            from jnius import autoclass
            LocationManager = autoclass('android.location.LocationManager')
            location = self.location_manager.getLastKnownLocation(LocationManager.GPS_PROVIDER)
            if location:
                return (location.getLatitude(), location.getLongitude())
        except Exception as e:
            logger.error(f"Failed to get last location: {e}")
        return None
    
    def is_gps_available(self) -> bool:
        try:
            from jnius import autoclass
            LocationManager = autoclass('android.location.LocationManager')
            return self.location_manager.isProviderEnabled(LocationManager.GPS_PROVIDER)
        except Exception:
            return False