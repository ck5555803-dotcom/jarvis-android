#!/usr/bin/env python3
"""Survival Guide Screen - Browse guides, panic mode, doomsday mode"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.list import OneLineListItem, MDList, TwoLineListItem
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
import logging

logger = logging.getLogger(__name__)


class SurvivalScreen(Screen):
    """Survival guide browser and emergency modes"""
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.dialog = None
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        toolbar = MDTopAppBar(
            title="Survival Guide",
            elevation=4,
            md_bg_color=(1, 0.8, 0, 1),
            specific_text_color=(0, 0, 0, 1),
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            right_action_items=[
                ["alert", lambda x: self.activate_panic()],
                ["weather-night", lambda x: self.activate_doomsday()],
            ]
        )
        layout.add_widget(toolbar)
        
        # Emergency buttons
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, padding=10, spacing=10)
        panic_btn = MDRaisedButton(text="🚨 PANIC MODE", md_bg_color=(1, 0, 0, 1), size_hint_x=0.5,
                                  on_release=lambda x: self.activate_panic())
        doomsday_btn = MDRaisedButton(text="☢️ DOOMSDAY", md_bg_color=(0.3, 0.3, 0.3, 1), size_hint_x=0.5,
                                     on_release=lambda x: self.activate_doomsday())
        btn_layout.add_widget(panic_btn)
        btn_layout.add_widget(doomsday_btn)
        layout.add_widget(btn_layout)
        
        scroll = ScrollView()
        self.guide_list = MDList()
        scroll.add_widget(self.guide_list)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
        self.refresh_guides()
    
    def refresh_guides(self):
        self.guide_list.clear_widgets()
        if not self.app or not self.app.guide_loader:
            return
        
        for guide in self.app.guide_loader.guides:
            title = guide.get('title', 'Unknown')
            verified = guide.get('verified', False)
            item = TwoLineListItem(
                text=title,
                secondary_text=f"{'✅ Verified' if verified else '⚠️ Unverified'} - {len(guide.get('options', []))} options",
                on_release=lambda x, t=title: self.show_guide(t)
            )
            self.guide_list.add_widget(item)
    
    def show_guide(self, title: str):
        if not self.app or not self.app.guide_loader:
            return
        guide = self.app.guide_loader.get_guide(title)
        if not guide:
            return
        
        options = guide.get('options', [])
        sources = guide.get('sources', [])
        
        content = MDBoxLayout(orientation='vertical', spacing=10, padding=10, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        for i, opt in enumerate(options, 1):
            content.add_widget(MDLabel(text=f"{i}. {opt}", size_hint_y=None, height=80, text_size=(300, None)))
        
        if sources:
            content.add_widget(MDLabel(text=f"\nSources: {', '.join(sources)}", size_hint_y=None, height=40,
                                     theme_text_color="Secondary", font_style="Caption"))
        
        scroll = ScrollView()
        scroll.add_widget(content)
        
        self.dialog = MDDialog(
            title=title,
            type="custom",
            content_cls=scroll,
            size_hint=(0.95, 0.85),
            buttons=[
                MDIconButton(icon="close", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="🔊 Read Aloud", on_release=lambda x: self.read_guide_aloud(guide))
            ]
        )
        self.dialog.open()
    
    def read_guide_aloud(self, guide):
        if self.app and self.app.tts_engine:
            options = guide.get('options', [])
            if options:
                self.app.tts_engine.speak(options[0])
    
    def activate_panic(self):
        from jarvis.survival.panic import PanicMode
        pm = PanicMode(self.app.guide_loader, self.app.tts_engine if self.app else None)
        pm.activate("emergency")
        self.show_toast("PANIC MODE ACTIVATED")
    
    def activate_doomsday(self):
        from jarvis.survival.doomsday import DoomsdayMode
        dd = DoomsdayMode(self.app.guide_loader, self.app.master_folder)
        dd.activate()
        # Generate printable backup
        backup_path = self.app.master_folder.backups_path / 'survival_backup.txt'
        dd.generate_printable_backup(backup_path)
        self.show_toast(f"Doomsday mode + backup: {backup_path.name}")
    
    def go_back(self):
        self.app.root.current = 'chat'
    
    def show_toast(self, message):
        from kivymd.toast import toast
        toast(message)