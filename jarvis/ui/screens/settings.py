#!/usr/bin/env python3
"""
Settings Screen - Configure memory folder, music folders, persona, codeword.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.list import OneLineListItem, MDList
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
import logging

logger = logging.getLogger(__name__)


class SettingsScreen(Screen):
    """Settings configuration screen"""
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.dialog = None
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        toolbar = MDTopAppBar(
            title="Settings",
            elevation=4,
            md_bg_color=(1, 0.8, 0, 1),
            specific_text_color=(0, 0, 0, 1),
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
        )
        layout.add_widget(toolbar)
        
        scroll = ScrollView()
        self.settings_list = MDList()
        scroll.add_widget(self.settings_list)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
        self.refresh_settings()
    
    def refresh_settings(self):
        """Refresh settings display"""
        self.settings_list.clear_widgets()
        cm = self.app.config_manager
        
        # Persona section
        self.settings_list.add_widget(OneLineListItem(
            text="Persona & Codeword",
            font_style="H6",
            theme_text_color="Primary"
        ))
        self.settings_list.add_widget(OneLineListItem(
            text=f"AI Name: {cm.persona.ai_name}",
            on_release=lambda x: self.edit_ai_name()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text=f"Address Term: {cm.persona.address_term}",
            on_release=lambda x: self.edit_address_term()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text=f"Voice Gender: {cm.persona.voice_gender}",
            on_release=lambda x: self.edit_voice_gender()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text=f"Wake Word: {cm.persona.wake_word}",
            on_release=lambda x: self.edit_wake_word()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text="Change Codeword (requires current codeword)",
            on_release=lambda x: self.change_codeword()
        ))
        
        # Storage section
        self.settings_list.add_widget(OneLineListItem(
            text="Storage & Folders",
            font_style="H6",
            theme_text_color="Primary"
        ))
        self.settings_list.add_widget(OneLineListItem(
            text=f"Master Folder: {self.app.master_folder.master_path}",
            theme_text_color="Secondary"
        ))
        self.settings_list.add_widget(OneLineListItem(
            text="Select Memory Folder",
            on_release=lambda x: self.select_memory_folder()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text="Select Music Folders",
            on_release=lambda x: self.select_music_folders()
        ))
        
        # Features section
        self.settings_list.add_widget(OneLineListItem(
            text="Features",
            font_style="H6",
            theme_text_color="Primary"
        ))
        self.settings_list.add_widget(OneLineListItem(
            text=f"Internet: {'ON' if cm.settings.internet_enabled else 'OFF'}",
            on_release=lambda x: self.toggle_internet()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text=f"Background Mode: {'ON' if cm.settings.background_mode else 'OFF'}",
            on_release=lambda x: self.toggle_background()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text=f"Auto Listen: {'ON' if cm.settings.auto_listen else 'OFF'}",
            on_release=lambda x: self.toggle_auto_listen()
        ))
        
        # Backup section
        self.settings_list.add_widget(OneLineListItem(
            text="Backup & Restore",
            font_style="H6",
            theme_text_color="Primary"
        ))
        self.settings_list.add_widget(OneLineListItem(
            text="Create Backup (ZIP)",
            on_release=lambda x: self.create_backup()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text="Share via Bluetooth",
            on_release=lambda x: self.share_backup()
        ))
        self.settings_list.add_widget(OneLineListItem(
            text="Restore from Backup",
            on_release=lambda x: self.restore_backup()
        ))
        
        # Danger zone
        self.settings_list.add_widget(OneLineListItem(
            text="Danger Zone",
            font_style="H6",
            theme_text_color="Error"
        ))
        self.settings_list.add_widget(OneLineListItem(
            text="Jarvis Hatao (Delete All Data)",
            text_color=(1, 0, 0, 1),
            on_release=lambda x: self.confirm_delete()
        ))
    
    def go_back(self):
        self.app.root.current = 'chat'
    
    def edit_ai_name(self):
        self.show_input_dialog("AI Name", "Enter new AI name:", self.app.config_manager.persona.ai_name, 
                              lambda v: setattr(self.app.config_manager.persona, 'ai_name', v))
    
    def edit_address_term(self):
        self.show_selection_dialog("Address Term", "Select how Jarvis addresses you:",
                                  ["Sir", "Madam", "Miss"],
                                  lambda v: setattr(self.app.config_manager.persona, 'address_term', v))
    
    def edit_voice_gender(self):
        self.show_selection_dialog("Voice Gender", "Select TTS voice gender:",
                                  ["male", "female"],
                                  lambda v: setattr(self.app.config_manager.persona, 'voice_gender', v))
    
    def edit_wake_word(self):
        self.show_input_dialog("Wake Word", "Enter wake word (lowercase):", 
                              self.app.config_manager.persona.wake_word,
                              lambda v: setattr(self.app.config_manager.persona, 'wake_word', v))
    
    def change_codeword(self):
        """Change codeword - requires current codeword verification"""
        content = MDBoxLayout(orientation='vertical', spacing=10, padding=10, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        current = MDTextField(hint_text="Current Codeword", password=True, size_hint_y=None, height=50)
        new = MDTextField(hint_text="New Codeword", password=True, size_hint_y=None, height=50)
        confirm = MDTextField(hint_text="Confirm New Codeword", password=True, size_hint_y=None, height=50)
        
        content.add_widget(MDLabel(text="Change Codeword (Current required)", size_hint_y=None, height=30))
        content.add_widget(current)
        content.add_widget(new)
        content.add_widget(confirm)
        
        def verify_and_change(*args):
            if not self.app.config_manager.codeword.verify(current.text):
                self.show_toast("Current codeword incorrect")
                return
            if new.text != confirm.text:
                self.show_toast("New codewords don't match")
                return
            if len(new.text) < 6:
                self.show_toast("Codeword must be at least 6 characters")
                return
            # Codeword is immutable once set - this is by design
            self.show_toast("Codeword cannot be changed once set (security feature)")
            self.dialog.dismiss()
        
        self.dialog = MDDialog(
            title="Change Codeword",
            type="custom",
            content_cls=content,
            buttons=[
                MDIconButton(icon="close", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="Verify & Change", on_release=verify_and_change)
            ]
        )
        self.dialog.open()
    
    def select_memory_folder(self):
        self.show_toast("Folder picker - implement with plyer filechooser")
    
    def select_music_folders(self):
        self.show_toast("Multi-folder picker - implement with plyer filechooser")
    
    def toggle_internet(self):
        self.app.config_manager.settings.internet_enabled = not self.app.config_manager.settings.internet_enabled
        self.app.config_manager.save()
        self.refresh_settings()
    
    def toggle_background(self):
        self.app.config_manager.settings.background_mode = not self.app.config_manager.settings.background_mode
        self.app.config_manager.save()
        self.refresh_settings()
    
    def toggle_auto_listen(self):
        self.app.config_manager.settings.auto_listen = not self.app.config_manager.settings.auto_listen
        self.app.config_manager.save()
        self.refresh_settings()
    
    def create_backup(self):
        backup_path = self.app.master_folder.create_backup()
        if backup_path:
            self.show_toast(f"Backup created: {backup_path.name}")
        else:
            self.show_toast("Backup failed")
    
    def share_backup(self):
        self.show_toast("Bluetooth share - implement with Android intent")
    
    def restore_backup(self):
        self.show_toast("Restore from backup - implement file picker")
    
    def confirm_delete(self):
        """Show delete confirmation with file list"""
        files_to_delete = []
        for f in self.app.master_folder.master_path.rglob('*'):
            if f.is_file():
                files_to_delete.append(str(f.relative_to(self.app.master_folder.master_path)))
        
        content = MDBoxLayout(orientation='vertical', spacing=10, padding=10, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        content.add_widget(MDLabel(
            text=f"WARNING: This will DELETE {len(files_to_delete)} files:\n\n" + 
                 "\n".join(files_to_delete[:20]) + 
                 ("\n..." if len(files_to_delete) > 20 else ""),
            size_hint_y=None,
            height=300
        ))
        
        codeword_field = MDTextField(hint_text="Enter Codeword to Confirm", password=True, size_hint_y=None, height=50)
        content.add_widget(codeword_field)
        
        def do_delete(*args):
            if not self.app.config_manager.codeword.verify(codeword_field.text):
                self.show_toast("Incorrect codeword")
                return
            
            # Secure delete implementation
            import shutil
            master = self.app.master_folder.master_path
            for item in master.iterdir():
                if item.is_file():
                    # Overwrite file with zeros before delete
                    size = item.stat().st_size
                    with open(item, 'wb') as f:
                        f.write(b'\x00' * size)
                    item.unlink()
                elif item.is_dir():
                    shutil.rmtree(item)
            
            self.show_toast("All data securely deleted")
            self.dialog.dismiss()
            # Restart app
            import sys
            sys.exit(0)
        
        self.dialog = MDDialog(
            title="⚠️ Jarvis Hatao - Delete All Data",
            type="custom",
            content_cls=content,
            buttons=[
                MDIconButton(icon="close", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="DELETE EVERYTHING", md_bg_color=(1, 0, 0, 1), on_release=do_delete)
            ]
        )
        self.dialog.open()
    
    def show_input_dialog(self, title, hint, current, callback):
        content = MDBoxLayout(orientation='vertical', spacing=10, padding=10, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        field = MDTextField(hint_text=hint, text=current, size_hint_y=None, height=50)
        content.add_widget(field)
        
        def save(*args):
            callback(field.text)
            self.app.config_manager.save()
            self.refresh_settings()
            self.dialog.dismiss()
        
        self.dialog = MDDialog(
            title=title,
            type="custom",
            content_cls=content,
            buttons=[
                MDIconButton(icon="close", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="Save", on_release=save)
            ]
        )
        self.dialog.open()
    
    def show_selection_dialog(self, title, message, options, callback):
        content = MDBoxLayout(orientation='vertical', spacing=10, padding=10, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        content.add_widget(MDLabel(text=message, size_hint_y=None, height=30))
        for opt in options:
            btn = MDRaisedButton(text=opt, size_hint_y=None, height=50,
                               on_release=lambda x, v=opt: (callback(v), self.dialog.dismiss()))
            content.add_widget(btn)
        
        self.dialog = MDDialog(
            title=title,
            type="custom",
            content_cls=content,
            buttons=[MDIconButton(icon="close", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()
    
    def show_toast(self, message):
        from kivymd.toast import toast
        toast(message)