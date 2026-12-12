"""
Feature Request Box Screen (Part 2)
User can request new features for Jarvis or Kajal
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.metrics import dp
from services.feature_request import feature_request_box
from utils.logger import logger


class FeatureRequestScreen(Screen):
    """Feature request box screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'feature_request'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Naya Feature Jodein", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        hint = Label(
            text="Mujhe photo wala feature chahiye ya alarm chahiye",
            size_hint_y=None, height=dp(30)
        )
        layout.add_widget(hint)

        self.text_input = TextInput(
            hint_text="Feature request likhein...",
            multiline=True, size_hint_y=0.35
        )
        layout.add_widget(self.text_input)

        sector_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
        sector_label = Label(text="Sector:", size_hint_x=0.3)
        sector_layout.add_widget(sector_label)
        self.sector_spinner = Spinner(
            text="jarvis",
            values=("jarvis", "kajal"),
            size_hint_x=0.7
        )
        sector_layout.add_widget(self.sector_spinner)
        layout.add_widget(sector_layout)

        add_btn = Button(text="Add Feature", size_hint_y=None, height=dp(50))
        add_btn.bind(on_press=self.add_request)
        layout.add_widget(add_btn)

        self.status_label = Label(text="", size_hint_y=None, height=dp(40))
        layout.add_widget(self.status_label)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def add_request(self, instance):
        try:
            request_text = self.text_input.text.strip()
            if not request_text:
                self.status_label.text = "Please likhein feature request."
                return

            sector = self.sector_spinner.text
            result = feature_request_box.add_feature_request(request_text, sector=sector)

            if result.get('success'):
                self.status_label.text = result.get('message', "Feature save ho gaya.")
                self.text_input.text = ""
            else:
                self.status_label.text = result.get('message', "Feature save nahi ho paaya.")
        except Exception as e:
            logger.error(f"Failed to add feature request: {e}", feature="ui_feature_request")
            self.status_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
