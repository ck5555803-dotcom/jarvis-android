#!/usr/bin/env python3
"""
Background Service - Android Foreground Service for screen-off operation.
Handles continuous listening, GPS tracking, Bluetooth scanning.
"""

import logging
from kivy.app import App
from kivy.clock import Clock
from android import AndroidService
from jnius import autoclass

logger = logging.getLogger(__name__)

# Android classes
Context = autoclass('android.content.Context')
Intent = autoclass('android.content.Intent')
Notification = autoclass('android.app.Notification')
NotificationChannel = autoclass('android.app.NotificationChannel')
NotificationManager = autoclass('android.app.NotificationManager')
PendingIntent = autoclass('android.app.PendingIntent')
Build = autoclass('android.os.Build')
PowerManager = autoclass('android.os.PowerManager')


class JarvisService(AndroidService):
    """Jarvis Background Service"""
    
    def __init__(self):
        super().__init__()
        self.running = False
        self.wake_lock = None
        self.notification_id = 1001
        self.channel_id = "jarvis_service_channel"
        
    def start(self, **kwargs):
        """Start the foreground service"""
        self.running = True
        self.create_notification_channel()
        self.show_foreground_notification()
        self.acquire_wake_lock()
        logger.info("Jarvis background service started")
        
        # Schedule periodic tasks
        Clock.schedule_interval(self.periodic_check, 30)
        
    def stop(self):
        """Stop the service"""
        self.running = False
        self.release_wake_lock()
        self.stop_foreground()
        logger.info("Jarvis background service stopped")
    
    def create_notification_channel(self):
        """Create notification channel for Android 8+"""
        if Build.VERSION.SDK_INT >= 26:
            channel = NotificationChannel(
                self.channel_id,
                "Jarvis Background Service",
                NotificationManager.IMPORTANCE_LOW
            )
            channel.setDescription("Keeps Jarvis running for voice activation")
            channel.setSound(None, None)
            
            manager = self.getSystemService(Context.NOTIFICATION_SERVICE)
            manager.createNotificationChannel(channel)
    
    def show_foreground_notification(self):
        """Show persistent foreground notification"""
        # Create intent to open app when notification tapped
        intent = Intent(self, autoclass('org.kivy.android.PythonActivity'))
        intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP)
        pending_intent = PendingIntent.getActivity(
            self, 0, intent, PendingIntent.FLAG_IMMUTABLE
        )
        
        # Build notification
        builder = Notification.Builder(self, self.channel_id)
        builder.setContentTitle("Jarvis AI Assistant")
        builder.setContentText("Listening for 'Jarvis'...")
        builder.setSmallIcon(self.getApplicationInfo().icon)
        builder.setContentIntent(pending_intent)
        builder.setOngoing(True)
        builder.setPriority(Notification.PRIORITY_LOW)
        builder.setCategory(Notification.CATEGORY_SERVICE)
        
        notification = builder.build()
        self.startForeground(self.notification_id, notification)
    
    def acquire_wake_lock(self):
        """Acquire partial wake lock for background operation"""
        pm = self.getSystemService(Context.POWER_SERVICE)
        self.wake_lock = pm.newWakeLock(
            PowerManager.PARTIAL_WAKE_LOCK,
            "Jarvis::WakeLock"
        )
        self.wake_lock.acquire()
        logger.debug("Wake lock acquired")
    
    def release_wake_lock(self):
        """Release wake lock"""
        if self.wake_lock and self.wake_lock.isHeld():
            self.wake_lock.release()
            logger.debug("Wake lock released")
    
    def periodic_check(self, dt):
        """Periodic background tasks"""
        if not self.running:
            return False
        
        # Check if voice activation needed
        # Check GPS location
        # Check Bluetooth connections
        # This will be expanded in later phases
        logger.debug("Background service periodic check")
        return True


# Service entry point
def service_start(**kwargs):
    """Called by Android when service starts"""
    service = JarvisService()
    service.start(**kwargs)
    return service


def service_stop(service):
    """Called by Android when service stops"""
    if service:
        service.stop()


# For direct testing
if __name__ == '__main__':
    service = JarvisService()
    service.start()