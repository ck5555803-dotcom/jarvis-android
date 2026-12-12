"""
Emergency AI Screen (Feature 1)
Offline AI assistant that works without internet or electricity
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from services.emergency_ai import emergency_ai
from utils.logger import logger


class EmergencyScreen(Screen):
    """Emergency AI screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'emergency'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Emergency AI", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        desc = Label(
            text="Bina internet aur bina bijli ke kaam kare. Offline emergency assistant.",
            size_hint_y=None, height=dp(50)
        )
        layout.add_widget(desc)

        self.input = TextInput(
            hint_text="Emergency query likhein...",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.input)

        ask_btn = Button(text="Poochein", size_hint_y=None, height=dp(50))
        ask_btn.bind(on_press=self.ask_emergency)
        layout.add_widget(ask_btn)

        self.result_label = Label(text="", size_hint_y=0.4, halign='left', valign='top')
        self.result_label.bind(width=lambda *x: self.result_label.setter('text_size')(self.result_label, (None, None)))
        layout.add_widget(self.result_label)

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))

        activate_btn = Button(text="Emergency Mode ON")
        activate_btn.bind(on_press=self.activate_mode)
        btn_layout.add_widget(activate_btn)

        deactivate_btn = Button(text="Emergency Mode OFF")
        deactivate_btn.bind(on_press=self.deactivate_mode)
        btn_layout.add_widget(deactivate_btn)

        layout.add_widget(btn_layout)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def ask_emergency(self, instance):
        try:
            query = self.input.text.strip()
            if not query:
                self.result_label.text = "Please query likhein."
                return
            response = emergency_ai.get_response(query)
            self.result_label.text = f"Emergency AI: {response}"
        except Exception as e:
            logger.error(f"Failed to get emergency response: {e}", feature="ui_emergency")
            self.result_label.text = "Error aaya hai."

    def activate_mode(self, instance):
        try:
            emergency_ai.activate_emergency_mode()
            self.result_label.text = "Emergency mode activate ho gaya."
        except Exception as e:
            logger.error(f"Failed to activate emergency mode: {e}", feature="ui_emergency")
            self.result_label.text = "Error aaya hai."

    def deactivate_mode(self, instance):
        try:
            emergency_ai.deactivate_emergency_mode()
            self.result_label.text = "Emergency mode deactivate ho gaya."
        except Exception as e:
            logger.error(f"Failed to deactivate emergency mode: {e}", feature="ui_emergency")
            self.result_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
