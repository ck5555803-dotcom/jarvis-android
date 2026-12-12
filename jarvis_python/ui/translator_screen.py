"""
Offline Translator Screen (Feature 39)
Hindi <-> English translation without internet
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.metrics import dp
from services.translator import offline_translator
from utils.logger import logger


class TranslatorScreen(Screen):
    """Offline Hindi-English translator screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'translator'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Offline Translator", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        desc = Label(
            text="Hindi <-> English anuvad. Internet bina bhi kaam karega.",
            size_hint_y=None, height=dp(40)
        )
        layout.add_widget(desc)

        self.text_input = TextInput(
            hint_text="Text likhein jiska anuvad karna hai...",
            multiline=True, size_hint_y=0.35
        )
        layout.add_widget(self.text_input)

        direction_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
        direction_label = Label(text="Direction:", size_hint_x=0.3)
        direction_layout.add_widget(direction_label)
        self.direction_spinner = Spinner(
            text="Hindi to English",
            values=("Hindi to English", "English to Hindi", "Hinglish to Hindi"),
            size_hint_x=0.7
        )
        direction_layout.add_widget(self.direction_spinner)
        layout.add_widget(direction_layout)

        translate_btn = Button(text="Anuvad Karein", size_hint_y=None, height=dp(50))
        translate_btn.bind(on_press=self.translate)
        layout.add_widget(translate_btn)

        self.result_label = Label(text="", size_hint_y=0.3, halign='left', valign='top')
        self.result_label.bind(width=lambda *x: self.result_label.setter('text_size')(self.result_label, (None, None)))
        layout.add_widget(self.result_label)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def translate(self, instance):
        try:
            text = self.text_input.text.strip()
            if not text:
                self.result_label.text = "Please likhein text."
                return

            direction = self.direction_spinner.text

            if direction == "Hindi to English":
                result = offline_translator.translate_hindi_to_english(text)
            elif direction == "English to Hindi":
                result = offline_translator.translate_english_to_hindi(text)
            else:
                result = offline_translator.translate_hinglish_to_hindi(text)

            self.result_label.text = f"Anuvad: {result}"
        except Exception as e:
            logger.error(f"Failed to translate: {e}", feature="ui_translator")
            self.result_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
