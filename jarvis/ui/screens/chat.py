#!/usr/bin/env python3
"""
Chat Screen - Main chat window with voice mode, Chat History, and Chat History List buttons.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.properties import BooleanProperty, ListProperty
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.list import OneLineListItem, MDList
from kivymd.uix.dialog import MDDialog
from kivymd.uix.boxlayout import MDBoxLayout
import logging

logger = logging.getLogger(__name__)


class ChatScreen(Screen):
    """Main chat window"""
    
    is_recording_history = BooleanProperty(False)
    chat_history = ListProperty([])
    current_session_messages = ListProperty([])
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.dialog = None
        self.history_dialog = None
        self.build_ui()
        
    def build_ui(self):
        """Build the chat UI"""
        layout = BoxLayout(orientation='vertical')
        
        # Top App Bar
        toolbar = MDTopAppBar(
            title=f"{self.app.config_manager.persona.ai_name}",
            elevation=4,
            md_bg_color=(1, 0.8, 0, 1),  # Yellow
            specific_text_color=(0, 0, 0, 1),
            left_action_items=[["menu", lambda x: self.show_settings()]],
            right_action_items=[
                ["history", lambda x: self.toggle_chat_history()],
                ["format-list-bulleted", lambda x: self.show_history_list()],
            ]
        )
        layout.add_widget(toolbar)
        
        # Chat messages area
        self.messages_scroll = ScrollView()
        self.messages_list = MDList()
        self.messages_scroll.add_widget(self.messages_list)
        layout.add_widget(self.messages_scroll)
        
        # Input area
        input_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, padding=10, spacing=10)
        
        self.text_input = TextInput(
            hint_text="Type message...",
            multiline=False,
            size_hint_x=0.7,
            font_size=16
        )
        self.text_input.bind(on_text_validate=self.on_send_text)
        input_layout.add_widget(self.text_input)
        
        self.voice_btn = MDRaisedButton(
            text="🎤 Voice",
            size_hint_x=0.3,
            md_bg_color=(1, 0.8, 0, 1),
            on_release=self.toggle_voice_mode
        )
        input_layout.add_widget(self.voice_btn)
        
        layout.add_widget(input_layout)
        self.add_widget(layout)
        
        # Add welcome message
        Clock.schedule_once(self.add_welcome_message, 0.5)
    
    def add_welcome_message(self, dt):
        """Add initial greeting"""
        persona = self.app.config_manager.persona
        greeting = f"Initialising {persona.ai_name}. Hello {persona.address_term}, how can I help you?"
        self.add_message(greeting, is_user=False)
        # TTS speak
        if self.app and hasattr(self.app, 'tts_engine') and self.app.tts_engine:
            self.app.tts_engine.speak(greeting)
    
    def add_message(self, text: str, is_user: bool = True):
        """Add message to chat"""
        align = 'right' if is_user else 'left'
        color = (0.2, 0.6, 1, 1) if is_user else (0.4, 0.4, 0.4, 1)
        
        item = OneLineListItem(
            text=text,
            theme_text_color="Custom",
            text_color=(0, 0, 0, 1),
            bg_color=color,
            halign=align
        )
        self.messages_list.add_widget(item)
        
        # Auto-scroll to bottom
        Clock.schedule_once(lambda dt: setattr(self.messages_scroll, 'scroll_y', 0), 0.1)
        
        # Record if history recording active
        if self.is_recording_history:
            self.current_session_messages.append({
                'text': text,
                'is_user': is_user,
                'timestamp': Clock.get_time()
            })
    
    def on_send_text(self, instance):
        """Handle text message send"""
        text = instance.text.strip()
        if not text:
            return
        instance.text = ""
        self.add_message(text, is_user=True)
        self.process_command(text)
    
    def process_command(self, text: str):
        """Process user command via LLM"""
        if not self.app or not self.app.llm_engine:
            self.add_message("LLM not loaded. Please add model to master folder.", is_user=False)
            return
        
        # Detect language
        from jarvis.llm.prompt import LanguageDetector
        lang = LanguageDetector.detect(text)
        
        # Retrieve relevant guides
        guide_results = self.app.prompt_builder.retrieve_guides(text) if self.app.prompt_builder else []
        
        # Check guard
        needs_guard, guard_msg = self.app.prompt_builder.check_guard(text, guide_results, lang) if self.app.prompt_builder else (False, "")
        if needs_guard:
            self.add_message(guard_msg, is_user=False)
            return
        
        # Build prompt
        memory = self.app.memory_manager.get_all_facts() if self.app.memory_manager else {}
        corrections = self.app.memory_manager.get_corrections() if self.app.memory_manager else []
        
        system_prompt = self.app.prompt_builder.build_system_prompt(lang, memory, corrections) if self.app.prompt_builder else ""
        user_prompt = self.app.prompt_builder.build_user_prompt(text, self.current_session_messages) if self.app.prompt_builder else text
        
        full_prompt = f"{system_prompt}\n\n{user_prompt}"
        
        # Generate response
        response = self.app.llm_engine.generate(full_prompt, max_tokens=256, temperature=0.7)
        self.add_message(response, is_user=False)
        
        # TTS speak
        if hasattr(self.app, 'tts_engine') and self.app.tts_engine:
            self.app.tts_engine.speak(response)
    
    def toggle_voice_mode(self, instance):
        """Toggle voice listening mode"""
        if not hasattr(self, '_voice_active'):
            self._voice_active = False
        self._voice_active = not self._voice_active
        self.voice_btn.text = "🔴 Listening" if self._voice_active else "🎤 Voice"
        self.voice_btn.md_bg_color = (1, 0, 0, 1) if self._voice_active else (1, 0.8, 0, 1)
        logger.info(f"Voice mode: {'ON' if self._voice_active else 'OFF'}")
    
    def toggle_chat_history(self):
        """Toggle chat history recording for current session"""
        self.is_recording_history = not self.is_recording_history
        if self.is_recording_history:
            self.current_session_messages = []
            self.show_toast("Chat history recording STARTED")
        else:
            self.save_current_session()
            self.show_toast("Chat history recording STOPPED - session saved")
    
    def save_current_session(self):
        """Save current session to chat history"""
        if self.current_session_messages:
            session = {
                'messages': self.current_session_messages,
                'start_time': self.current_session_messages[0]['timestamp'] if self.current_session_messages else 0,
                'end_time': Clock.get_time(),
            }
            self.chat_history.append(session)
            self.app.config_manager.settings.chat_history = self.chat_history
            self.app.config_manager.save()
            logger.info(f"Saved chat session with {len(self.current_session_messages)} messages")
    
    def show_history_list(self):
        """Show list of past chat sessions"""
        if not self.history_dialog:
            content = MDBoxLayout(orientation='vertical', spacing=10, padding=10, size_hint_y=None)
            content.bind(minimum_height=content.setter('height'))
            
            if not self.chat_history:
                content.add_widget(Label(text="No chat history yet", size_hint_y=None, height=40))
            else:
                for i, session in enumerate(reversed(self.chat_history)):
                    msg_count = len(session.get('messages', []))
                    btn = MDRaisedButton(
                        text=f"Session {len(self.chat_history)-i} - {msg_count} messages",
                        size_hint_y=None,
                        height=50,
                        on_release=lambda x, idx=i: self.view_session(idx)
                    )
                    content.add_widget(btn)
            
            scroll = ScrollView()
            scroll.add_widget(content)
            
            self.history_dialog = MDDialog(
                title="Chat History List",
                type="custom",
                content_cls=scroll,
                size_hint=(0.9, 0.8),
                buttons=[
                    MDIconButton(icon="close", on_release=lambda x: self.history_dialog.dismiss())
                ]
            )
        self.history_dialog.open()
    
    def view_session(self, index: int):
        """View a specific chat session"""
        self.history_dialog.dismiss()
        session = self.chat_history[-(index+1)]
        # TODO: Implement session view screen
        self.show_toast(f"Viewing session {index+1} - {len(session['messages'])} messages")
    
    def show_settings(self):
        """Navigate to settings screen"""
        if self.app:
            self.app.root.current = 'settings'
    
    def show_toast(self, message: str):
        """Show toast message"""
        from kivymd.toast import toast
        toast(message)
    
    def on_leave(self):
        """Called when leaving chat screen - stop history recording"""
        if self.is_recording_history:
            self.is_recording_history = False
            self.save_current_session()
            logger.info("Left chat screen - auto-saved chat history")