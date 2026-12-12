"""
Survival Guide & Panic Mode Screen (Feature 32)
Survival tips and emergency panic mode
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from services.survival import survival_guide
from utils.logger import logger


class SurvivalScreen(Screen):
    """Survival guide and panic mode screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'survival'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Survival Guide", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        desc = Label(
            text="Survival guide aur panic mode. Musibat mein saath do.",
            size_hint_y=None, height=dp(50)
        )
        layout.add_widget(desc)

        self.topic_input = TextInput(
            hint_text="Topic likhein (jaise paani, aag, bhukamp)",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.topic_input)

        guide_btn = Button(text="Guide Dikhayein", size_hint_y=None, height=dp(50))
        guide_btn.bind(on_press=self.show_guide)
        layout.add_widget(guide_btn)

        self.result_label = Label(text="", size_hint_y=0.5, halign='left', valign='top')
        self.result_label.bind(width=lambda *x: self.result_label.setter('text_size')(self.result_label, (None, None)))
        layout.add_widget(self.result_label)

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))

        panic_btn = Button(text="Panic Mode ON")
        panic_btn.bind(on_press=self.activate_panic)
        btn_layout.add_widget(panic_btn)

        contacts_btn = Button(text="Emergency Contacts")
        contacts_btn.bind(on_press=self.show_contacts)
        btn_layout.add_widget(contacts_btn)

        layout.add_widget(btn_layout)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def show_guide(self, instance):
        try:
            topic = self.topic_input.text.strip().lower()
            if not topic:
                guides = survival_guide.get_survival_guide()
                if guides:
                    topics = list(guides.keys())[:10]
                    self.result_label.text = "Available topics: " + ", ".join(topics)
                else:
                    self.result_label.text = "Koi guide available nahi."
            else:
                guide = survival_guide.get_survival_guide(topic)
                if guide:
                    options = guide.get('options', [])
                    self.result_label.text = f"Guide: {topic}\n\n" + "\n".join(options[:3])
                else:
                    self.result_label.text = f"Topic '{topic}' ke liye koi guide nahi mila."
        except Exception as e:
            logger.error(f"Failed to show guide: {e}", feature="ui_survival")
            self.result_label.text = "Error aaya hai."

    def activate_panic(self, instance):
        try:
            result = survival_guide.activate_panic_mode()
            self.result_label.text = result.get('message', "Panic mode activate ho gaya.")
        except Exception as e:
            logger.error(f"Failed to activate panic mode: {e}", feature="ui_survival")
            self.result_label.text = "Error aaya hai."

    def show_contacts(self, instance):
        try:
            contacts = survival_guide.get_emergency_contacts()
            if contacts:
                self.result_label.text = "Emergency Contacts: " + str(contacts)[:200]
            else:
                self.result_label.text = "Koi contact nahi mila."
        except Exception as e:
            logger.error(f"Failed to show contacts: {e}", feature="ui_survival")
            self.result_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
