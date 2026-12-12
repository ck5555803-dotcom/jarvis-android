"""
SMS Screen
Send SMS messages
Part of feature: Phone Bridge (Feature 41)
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from services.sms import sms
from utils.logger import logger


class SMSScreen(Screen):
    """SMS sending screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'sms'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Send SMS", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        self.phone_input = TextInput(
            hint_text="Phone number",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.phone_input)

        self.message_input = TextInput(
            hint_text="Message likhein",
            multiline=True, size_hint_y=0.3
        )
        layout.add_widget(self.message_input)

        send_btn = Button(text="Send SMS Karo", size_hint_y=None, height=dp(50))
        send_btn.bind(on_press=self.send_sms)
        layout.add_widget(send_btn)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.status_label = Label(text="", size_hint_y=None, height=dp(30))
        layout.add_widget(self.status_label)

        self.add_widget(layout)

    def send_sms(self, instance):
        try:
            phone = self.phone_input.text.strip()
            message = self.message_input.text.strip()
            if not phone or not message:
                self.status_label.text = "Please phone number aur message likhen."
                return
            result = sms.send_sms(phone, message)
            if result["success"]:
                self.status_label.text = "SMS composition khula gaya"
            else:
                self.status_label.text = result["message"]
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}", feature="ui_sms")
            self.status_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'