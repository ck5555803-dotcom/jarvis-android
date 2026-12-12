"""
Offline GPS & Navigation Screen (Features 33, 34, 47)
Offline GPS and turn-by-turn navigation without internet
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from services.maps import offline_navigation
from utils.logger import logger


class MapsScreen(Screen):
    """Offline GPS and navigation screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'maps'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Offline GPS Navigation", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        desc = Label(
            text="Offline GPS aur turn-by-turn navigation. Internet ki zarurat nahi.",
            size_hint_y=None, height=dp(50)
        )
        layout.add_widget(desc)

        self.lat_input = TextInput(
            hint_text="Latitude (jaise 28.6139)",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.lat_input)

        self.lng_input = TextInput(
            hint_text="Longitude (jaise 77.2090)",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.lng_input)

        self.status_label = Label(text="", size_hint_y=None, height=dp(40))
        layout.add_widget(self.status_label)

        btn_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(160), spacing=dp(10))

        gps_btn = Button(text="GPS ON Karein")
        gps_btn.bind(on_press=self.enable_gps)
        btn_layout.add_widget(gps_btn)

        loc_btn = Button(text="Location Update Karein")
        loc_btn.bind(on_press=self.update_location)
        btn_layout.add_widget(loc_btn)

        nav_btn = Button(text="Navigation Shuru Karein")
        nav_btn.bind(on_press=self.start_navigation)
        btn_layout.add_widget(nav_btn)

        stop_btn = Button(text="Navigation Band Karein")
        stop_btn.bind(on_press=self.stop_navigation)
        btn_layout.add_widget(stop_btn)

        layout.add_widget(btn_layout)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def enable_gps(self, instance):
        try:
            offline_navigation.enable_gps()
            self.status_label.text = "GPS ON ho gaya."
        except Exception as e:
            logger.error(f"Failed to enable GPS: {e}", feature="ui_maps")
            self.status_label.text = "Error aaya hai."

    def update_location(self, instance):
        try:
            lat = float(self.lat_input.text.strip() or 0)
            lng = float(self.lng_input.text.strip() or 0)
            offline_navigation.update_location(lat, lng)
            self.status_label.text = f"Location update: {lat}, {lng}"
        except Exception as e:
            logger.error(f"Failed to update location: {e}", feature="ui_maps")
            self.status_label.text = "Error aaya hai."

    def start_navigation(self, instance):
        try:
            lat = float(self.lat_input.text.strip() or 0)
            lng = float(self.lng_input.text.strip() or 0)
            offline_navigation.start_navigation({"lat": lat, "lng": lng})
            self.status_label.text = f"Navigation shuru: {lat}, {lng}"
        except Exception as e:
            logger.error(f"Failed to start navigation: {e}", feature="ui_maps")
            self.status_label.text = "Error aaya hai."

    def stop_navigation(self, instance):
        try:
            offline_navigation.stop_navigation()
            self.status_label.text = "Navigation band ho gaya."
        except Exception as e:
            logger.error(f"Failed to stop navigation: {e}", feature="ui_maps")
            self.status_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
