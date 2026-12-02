#!/usr/bin/env python3
"""Panic Mode - One-tap emergency response"""
import logging
from typing import Optional, Callable
from kivy.clock import Clock
from kivy.core.window import Window

logger = logging.getLogger(__name__)


class PanicMode:
    """Emergency panic mode: flash screen, vibrate, read relevant guide"""
    
    def __init__(self, guide_loader, tts_engine=None):
        self.guide_loader = guide_loader
        self.tts_engine = tts_engine
        self.is_active = False
        self._flash_event = None
        
    def activate(self, topic: str = ""):
        """Activate panic mode"""
        self.is_active = True
        logger.info(f"Panic mode activated: {topic}")
        
        # Flash screen
        self._start_flash()
        
        # Vibrate
        self._vibrate()
        
        # Find relevant guide and read aloud
        if topic and self.guide_loader:
            results = self.guide_loader.search(topic)
            if results:
                guide = results[0]
                options = guide.get('options', [])
                if options and self.tts_engine:
                    self.tts_engine.speak(options[0])
        
        # Auto-deactivate after 30s
        Clock.schedule_once(lambda dt: self.deactivate(), 30)
    
    def deactivate(self):
        """Deactivate panic mode"""
        self.is_active = False
        self._stop_flash()
        logger.info("Panic mode deactivated")
    
    def _start_flash(self):
        """Flash screen red/white"""
        self._flash_count = 0
        def flash(dt):
            if not self.is_active:
                return False
            self._flash_count += 1
            if self._flash_count % 2 == 0:
                Window.clearcolor = (1, 0, 0, 1)
            else:
                Window.clearcolor = (1, 1, 1, 1)
            return True
        self._flash_event = Clock.schedule_interval(flash, 0.3)
    
    def _stop_flash(self):
        if self._flash_event:
            self._flash_event.cancel()
            self._flash_event = None
        Window.clearcolor = (0.1, 0.1, 0.1, 1)
    
    def _vibrate(self):
        """Vibrate device"""
        try:
            from jnius import autoclass
            Context = autoclass('android.content.Context')
            from android import activity
            vibrator = activity.getSystemService(Context.VIBRATOR_SERVICE)
            if vibrator:
                vibrator.vibrate(500)
        except Exception as e:
            logger.error(f"Vibrate failed: {e}")