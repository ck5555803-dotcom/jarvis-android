#!/usr/bin/env python3
"""Navigation Screen - GPS, turn-by-turn, celestial navigation"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.list import OneLineListItem, MDList, TwoLineListItem
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
import logging

logger = logging.getLogger(__name__)


class NavigationScreen(Screen):
    """Navigation screen with GPS, routing, and celestial navigation"""
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.dialog = None
        self.gps = None
        self.navigator = None
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        toolbar = MDTopAppBar(
            title="Navigation",
            elevation=4,
            md_bg_color=(1, 0.8, 0, 1),
            specific_text_color=(0, 0, 0, 1),
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
        )
        layout.add_widget(toolbar)
        
        # GPS status
        self.gps_label = MDLabel(
            text="GPS: Not started",
            size_hint_y=None,
            height=40,
            halign="center"
        )
        layout.add_widget(self.gps_label)
        
        # Control buttons
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, padding=10, spacing=10)
        gps_btn = MDRaisedButton(text="📍 Start GPS", size_hint_x=0.33, on_release=lambda x: self.toggle_gps())
        nav_btn = MDRaisedButton(text="🧭 Navigate", size_hint_x=0.33, on_release=lambda x: self.show_navigation_options())
        cel_btn = MDRaisedButton(text="⭐ Celestial", size_hint_x=0.34, on_release=lambda x: self.show_celestial())
        btn_layout.add_widget(gps_btn)
        btn_layout.add_widget(nav_btn)
        btn_layout.add_widget(cel_btn)
        layout.add_widget(btn_layout)
        
        scroll = ScrollView()
        self.info_list = MDList()
        scroll.add_widget(self.info_list)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
        self._init_gps()
    
    def _init_gps(self):
        from jarvis.navigation.gps import OfflineGPS
        self.gps = OfflineGPS()
        self.gps.init()
    
    def toggle_gps(self):
        if self.gps.is_tracking:
            self.gps.stop_tracking()
            self.gps_label.text = "GPS: Stopped"
        else:
            self.gps.start_tracking(self._on_location_update)
            self.gps_label.text = "GPS: Tracking..."
    
    def _on_location_update(self, location):
        lat, lon = location
        self.gps_label.text = f"GPS: {lat:.4f}, {lon:.4f}"
    
    def show_navigation_options(self):
        content = MDBoxLayout(orientation='vertical', spacing=10, padding=10, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        for text, callback in [
            ("Start Turn-by-Turn", self.start_turn_by_turn),
            ("Stop Navigation", self.stop_navigation),
        ]:
            btn = MDRaisedButton(text=text, size_hint_y=None, height=50, on_release=callback)
            content.add_widget(btn)
        
        self.dialog = MDDialog(
            title="Navigation Options",
            type="custom",
            content_cls=content,
            buttons=[MDIconButton(icon="close", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()
    
    def start_turn_by_turn(self):
        from jarvis.navigation.routing import TurnByTurnNavigator
        self.navigator = TurnByTurnNavigator(self.app.tts_engine if self.app else None)
        # Demo route (would come from user input)
        demo_route = [(28.6139, 77.2090), (28.6200, 77.2150), (28.6250, 77.2200)]
        self.navigator.set_route(demo_route)
        self.navigator.start_navigation()
        self.show_toast("Navigation started (demo route)")
        if self.dialog:
            self.dialog.dismiss()
    
    def stop_navigation(self):
        if self.navigator:
            self.navigator.stop_navigation()
        self.show_toast("Navigation stopped")
        if self.dialog:
            self.dialog.dismiss()
    
    def show_celestial(self):
        from jarvis.navigation.celestial import CelestialNavigation
        cn = CelestialNavigation()
        methods = cn.get_all_methods()
        
        content = MDBoxLayout(orientation='vertical', spacing=10, padding=10, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        for m in methods:
            item = TwoLineListItem(
                text=m['method'],
                secondary_text=m['best_time']
            )
            content.add_widget(item)
        
        # Tips
        for tip in cn.get_emergency_navigation_tips()[:5]:
            content.add_widget(MDLabel(text=f"• {tip}", size_hint_y=None, height=30, font_style="Caption"))
        
        scroll = ScrollView()
        scroll.add_widget(content)
        
        self.dialog = MDDialog(
            title="Celestial Navigation",
            type="custom",
            content_cls=scroll,
            size_hint=(0.95, 0.85),
            buttons=[MDIconButton(icon="close", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()
    
    def go_back(self):
        self.app.root.current = 'chat'
    
    def show_toast(self, message):
        from kivymd.toast import toast
        toast(message)