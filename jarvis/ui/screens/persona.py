#!/usr/bin/env python3
"""
Persona Setup Screen - First run configuration for AI name, address term, voice, wake word, and codeword.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.segmentedcontrol import MDSegmentedControl, MDSegmentedControlItem
import logging

logger = logging.getLogger(__name__)


class PersonaSetupScreen(Screen):
    """First-run persona and codeword setup"""
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        toolbar = MDTopAppBar(
            title="Welcome to Jarvis",
            elevation=4,
            md_bg_color=(1, 0.8, 0, 1),
            specific_text_color=(0, 0, 0, 1),
        )
        layout.add_widget(toolbar)
        
        scroll = ScrollView()
        content = MDBoxLayout(orientation='vertical', spacing=20, padding=20, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        # Welcome text
        content.add_widget(MDLabel(
            text="Initialising Jarvis...",
            font_style="H4",
            halign="center",
            size_hint_y=None,
            height=50,
            theme_text_color="Primary"
        ))
        content.add_widget(MDLabel(
            text="Configure your personal AI assistant",
            font_style="Body1",
            halign="center",
            size_hint_y=None,
            height=40,
            theme_text_color="Secondary"
        ))
        
        # AI Name
        self.ai_name_field = MDTextField(
            hint_text="AI Name",
            text="Jarvis",
            size_hint_y=None,
            height=60,
            helper_text="What should we call your AI?",
            helper_text_mode="on_focus"
        )
        content.add_widget(self.ai_name_field)
        
        # Address Term
        content.add_widget(MDLabel(
            text="How should Jarvis address you?",
            font_style="Subtitle1",
            size_hint_y=None,
            height=30
        ))
        self.address_control = MDSegmentedControl()
        for term in ["Sir", "Madam", "Miss"]:
            item = MDSegmentedControlItem(text=term)
            self.address_control.add_widget(item)
        self.address_control.children[0].active = True  # Default Sir
        content.add_widget(self.address_control)
        
        # Voice Gender
        content.add_widget(MDLabel(
            text="Voice Gender",
            font_style="Subtitle1",
            size_hint_y=None,
            height=30
        ))
        self.voice_control = MDSegmentedControl()
        for gender in ["Male", "Female"]:
            item = MDSegmentedControlItem(text=gender)
            self.voice_control.add_widget(item)
        self.voice_control.children[0].active = True  # Default Male
        content.add_widget(self.voice_control)
        
        # Wake Word
        self.wake_word_field = MDTextField(
            hint_text="Wake Word",
            text="jarvis",
            size_hint_y=None,
            height=60,
            helper_text="Word to activate voice mode (lowercase)",
            helper_text_mode="on_focus"
        )
        content.add_widget(self.wake_word_field)
        
        # Codeword (Critical - set once)
        content.add_widget(MDLabel(
            text="🔐 Security Codeword (SET ONCE - CANNOT BE CHANGED)",
            font_style="Subtitle1",
            size_hint_y=None,
            height=40,
            theme_text_color="Error",
            halign="center"
        ))
        content.add_widget(MDLabel(
            text="Required for: guide.json edits, memory export, factory reset.\nChoose carefully - this cannot be recovered if forgotten.",
            font_style="Caption",
            size_hint_y=None,
            height=50,
            theme_text_color="Secondary",
            halign="center"
        ))
        
        self.codeword_field = MDTextField(
            hint_text="Codeword (min 6 chars)",
            password=True,
            size_hint_y=None,
            height=60,
            helper_text="Will be Argon2id hashed",
            helper_text_mode="on_focus"
        )
        content.add_widget(self.codeword_field)
        
        self.codeword_confirm = MDTextField(
            hint_text="Confirm Codeword",
            password=True,
            size_hint_y=None,
            height=60
        )
        content.add_widget(self.codeword_confirm)
        
        # Complete button
        complete_btn = MDRaisedButton(
            text="COMPLETE SETUP",
            size_hint_y=None,
            height=60,
            md_bg_color=(1, 0.8, 0, 1),
            on_release=self.complete_setup
        )
        content.add_widget(complete_btn)
        
        scroll.add_widget(content)
        layout.add_widget(scroll)
        self.add_widget(layout)
    
    def complete_setup(self, instance):
        """Validate and save persona setup"""
        ai_name = self.ai_name_field.text.strip()
        address_term = self.get_active_segment(self.address_control)
        voice_gender = self.get_active_segment(self.voice_control).lower()
        wake_word = self.wake_word_field.text.strip().lower()
        codeword = self.codeword_field.text
        codeword_confirm = self.codeword_confirm.text
        
        # Validation
        if not ai_name:
            self.show_toast("AI Name required")
            return
        if not address_term:
            self.show_toast("Select address term")
            return
        if not wake_word:
            self.show_toast("Wake word required")
            return
        if len(codeword) < 6:
            self.show_toast("Codeword must be at least 6 characters")
            return
        if codeword != codeword_confirm:
            self.show_toast("Codewords don't match")
            return
        
        # Save via config manager
        success = self.app.config_manager.setup_persona(
            ai_name=ai_name,
            address_term=address_term,
            voice_gender=voice_gender,
            voice_language="hi-IN",
            wake_word=wake_word,
            codeword=codeword
        )
        
        if success:
            self.app.is_first_run = False
            self.app.root.current = 'chat'
            self.show_toast(f"Welcome {address_term}! {ai_name} is ready.")
            logger.info(f"Persona setup complete: {ai_name}, {address_term}, {voice_gender}")
        else:
            self.show_toast("Setup failed - check logs")
    
    def get_active_segment(self, control):
        for child in control.children:
            if child.active:
                return child.text
        return ""
    
    def show_toast(self, message):
        from kivymd.toast import toast
        toast(message)