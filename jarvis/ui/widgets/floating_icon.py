#!/usr/bin/env python3
"""
Floating Icon - Siri-like yellow animated overlay icon that persists across apps.
Draggable, long-press for drag mode (enlarged), yellow pulsing animation.
"""

from kivy.uix.widget import Widget
from kivy.graphics import Color, Ellipse, Line
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.properties import NumericProperty, BooleanProperty
import logging

logger = logging.getLogger(__name__)


class FloatingIcon(Widget):
    """Siri-like floating icon with yellow pulsing animation"""
    
    icon_size = NumericProperty(dp(60))
    drag_mode = BooleanProperty(False)
    pulse_phase = NumericProperty(0)
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.size = (self.icon_size, self.icon_size)
        self.size_hint = (None, None)
        self.pos = (dp(320), dp(100))  # Top-right default
        self.opacity = 0.9
        self._pulse_anim = None
        self._drag_start_pos = None
        self._is_dragging = False
        self.build_canvas()
    
    def build_canvas(self):
        """Build the icon graphics"""
        with self.canvas:
            # Outer glow ring
            self.glow_color = Color(1, 0.8, 0, 0.3)
            self.glow_ring = Line(
                circle=(self.center_x, self.center_y, self.icon_size/2 + 5),
                width=2
            )
            # Main icon circle
            self.icon_color = Color(1, 0.8, 0, 1)  # Yellow
            self.icon_circle = Ellipse(
                pos=self.pos,
                size=self.size
            )
            # Inner pulse ring
            self.pulse_color = Color(1, 1, 1, 0.4)
            self.pulse_ring = Line(
                circle=(self.center_x, self.center_y, self.icon_size/2 - 5),
                width=3
            )
            # Center dot (Siri-like)
            self.dot_color = Color(0, 0, 0, 1)
            self.center_dot = Ellipse(
                pos=(self.center_x - 5, self.center_y - 5),
                size=(10, 10)
            )
    
    def start(self):
        """Start the floating icon service"""
        if self.app and hasattr(self.app, 'root') and self.app.root:
            # Add to root window as overlay
            self.app.root.add_widget(self, index=len(self.app.root.children))
            self.start_pulse_animation()
            logger.info("Floating icon started")
    
    def stop(self):
        """Stop the floating icon"""
        self.stop_pulse_animation()
        if self.parent:
            self.parent.remove_widget(self)
        logger.info("Floating icon stopped")
    
    def start_pulse_animation(self):
        """Start yellow pulsing animation"""
        def pulse(dt):
            self.pulse_phase = (self.pulse_phase + 0.1) % 1.0
            # Animate glow alpha
            alpha = 0.2 + 0.3 * abs(self.pulse_phase - 0.5) * 2
            self.glow_color.a = alpha
            self.pulse_color.a = 0.2 + 0.2 * abs(self.pulse_phase - 0.5) * 2
        
        self._pulse_anim = Clock.schedule_interval(pulse, 1/30)
    
    def stop_pulse_animation(self):
        """Stop pulse animation"""
        if self._pulse_anim:
            self._pulse_anim.cancel()
            self._pulse_anim = None
    
    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.grab(self)
            self._drag_start_pos = (touch.x, touch.y)
            self._is_dragging = False
            # Long press detection for drag mode
            Clock.schedule_once(lambda dt: self.enter_drag_mode(), 0.5)
            return True
        return super().on_touch_down(touch)
    
    def on_touch_move(self, touch):
        if touch.grab_current is self:
            dx = touch.x - self._drag_start_pos[0]
            dy = touch.y - self._drag_start_pos[1]
            if abs(dx) > dp(10) or abs(dy) > dp(10):
                self._is_dragging = True
                if not self.drag_mode:
                    self.pos = (self.x + dx, self.y + dy)
                    self._drag_start_pos = (touch.x, touch.y)
                else:
                    # In drag mode - move freely
                    self.pos = (self.x + dx, self.y + dy)
                    self._drag_start_pos = (touch.x, touch.y)
            return True
        return super().on_touch_move(touch)
    
    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            if self._is_dragging:
                self._is_dragging = False
            else:
                # Tap - toggle voice mode
                if self.app and hasattr(self.app, 'root'):
                    chat_screen = self.app.root.get_screen('chat')
                    if chat_screen:
                        chat_screen.toggle_voice_mode(None)
            # Exit drag mode on release
            if self.drag_mode:
                self.exit_drag_mode()
            return True
        return super().on_touch_up(touch)
    
    def enter_drag_mode(self):
        """Enter drag mode - enlarge icon"""
        if not self.drag_mode and self._is_dragging:
            self.drag_mode = True
            anim = Animation(icon_size=dp(80), duration=0.2)
            anim.bind(on_progress=self._on_size_change)
            anim.start(self)
            # Visual feedback
            self.icon_color.rgba = (1, 1, 0, 1)  # Brighter yellow
            logger.debug("Entered drag mode")
    
    def exit_drag_mode(self):
        """Exit drag mode - restore normal size"""
        if self.drag_mode:
            self.drag_mode = False
            anim = Animation(icon_size=dp(60), duration=0.2)
            anim.bind(on_progress=self._on_size_change)
            anim.start(self)
            self.icon_color.rgba = (1, 0.8, 0, 1)  # Normal yellow
            logger.debug("Exited drag mode")
    
    def _on_size_change(self, animation, widget, progress):
        """Update canvas on size change"""
        self.size = (self.icon_size, self.icon_size)
        self.icon_circle.pos = self.pos
        self.icon_circle.size = self.size
        self.glow_ring.circle = (self.center_x, self.center_y, self.icon_size/2 + 5)
        self.pulse_ring.circle = (self.center_x, self.center_y, self.icon_size/2 - 5)
        self.center_dot.pos = (self.center_x - 5, self.center_y - 5)
    
    def on_pos(self, instance, value):
        """Update canvas when position changes"""
        self.icon_circle.pos = value
        self.glow_ring.circle = (self.center_x, self.center_y, self.icon_size/2 + 5)
        self.pulse_ring.circle = (self.center_x, self.center_y, self.icon_size/2 - 5)
        self.center_dot.pos = (self.center_x - 5, self.center_y - 5)
    
    def on_size(self, instance, value):
        """Update canvas when size changes"""
        self.icon_circle.size = value
        self.glow_ring.circle = (self.center_x, self.center_y, self.icon_size/2 + 5)
        self.pulse_ring.circle = (self.center_x, self.center_y, self.icon_size/2 - 5)
        self.center_dot.pos = (self.center_x - 5, self.center_y - 5)