"""
Contacts Screen
Phone contacts and dialing
Part of feature: Phone Bridge (Feature 40)
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from services.contacts import contacts
from utils.logger import logger


class ContactsScreen(Screen):
    """Contacts and dialing screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'contacts'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Contacts & Dialing", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        self.phone_input = TextInput(
            hint_text="Phone number jise daalna hai...",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.phone_input)

        dial_btn = Button(text="Call Karo", size_hint_y=None, height=dp(50))
        dial_btn.bind(on_press=self.dial_number)
        layout.add_widget(dial_btn)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def dial_number(self, instance):
        try:
            number = self.phone_input.text.strip()
            if not number:
                self.status_label.text = "Please number likhein."
                return
            result = contacts.call_number(number)
            if result:
                self.status_label.text = f"Calling {number}..."
            else:
                self.status_label.text = "Call fail - sirf Android par"
        except Exception as e:
            logger.error(f"Failed to dial: {e}", feature="ui_contacts")
            self.status_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'