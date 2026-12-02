#!/usr/bin/env python3
"""Chat History Screen - View past conversations"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.list import OneLineListItem, MDList
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
import logging

logger = logging.getLogger(__name__)


class ChatHistoryScreen(Screen):
    """Screen to view past chat sessions"""
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        toolbar = MDTopAppBar(
            title="Chat History",
            elevation=4,
            md_bg_color=(1, 0.8, 0, 1),
            specific_text_color=(0, 0, 0, 1),
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
        )
        layout.add_widget(toolbar)
        
        scroll = ScrollView()
        self.history_list = MDList()
        scroll.add_widget(self.history_list)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
        self.refresh_list()
    
    def refresh_list(self):
        self.history_list.clear_widgets()
        chat_screen = self.app.root.get_screen('chat')
        sessions = chat_screen.chat_history if chat_screen else []
        
        if not sessions:
            self.history_list.add_widget(OneLineListItem(
                text="No chat history yet",
                theme_text_color="Secondary"
            ))
            return
        
        for i, session in enumerate(reversed(sessions)):
            msgs = session.get('messages', [])
            count = len(msgs)
            preview = msgs[0]['text'][:40] if msgs else "Empty session"
            self.history_list.add_widget(OneLineListItem(
                text=f"Session {len(sessions)-i}: {count} msgs - {preview}...",
                on_release=lambda x, idx=i: self.view_session(idx, len(sessions))
            ))
    
    def view_session(self, index, total):
        session = self.app.root.get_screen('chat').chat_history[-(index+1)]
        msgs = session.get('messages', [])
        
        content = MDBoxLayout(orientation='vertical', spacing=5, padding=10, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        for m in msgs:
            who = "You" if m.get('is_user') else "Jarvis"
            color = (0.2, 0.6, 1, 1) if m.get('is_user') else (0.4, 0.4, 0.4, 1)
            item = OneLineListItem(text=f"{who}: {m['text']}", theme_text_color="Custom", text_color=color)
            content.add_widget(item)
        
        scroll = ScrollView()
        scroll.add_widget(content)
        
        dialog = MDDialog(
            title=f"Session {total-index}",
            type="custom",
            content_cls=scroll,
            size_hint=(0.9, 0.8),
            buttons=[MDIconButton(icon="close", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()
    
    def go_back(self):
        self.app.root.current = 'chat'