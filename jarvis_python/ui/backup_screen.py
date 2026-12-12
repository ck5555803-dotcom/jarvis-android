"""
Pen Drive Backup Screen (Feature 2)
Backup Jarvis to a single folder/file for sharing via Bluetooth/Pen Drive
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.metrics import dp
from services.pen_drive_backup import pen_drive_backup
from utils.logger import logger


class BackupScreen(Screen):
    """Pen Drive backup screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'backup'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Pen Drive Backup", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        desc = Label(
            text="Jarvis ka pura backup ek folder/file mein banayein. Bluetooth ya Pen Drive se share karein.",
            size_hint_y=None, height=dp(60)
        )
        layout.add_widget(desc)

        self.status_label = Label(text="", size_hint_y=None, height=dp(40))
        layout.add_widget(self.status_label)

        btn_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(160), spacing=dp(10))

        create_btn = Button(text="Backup Banayein")
        create_btn.bind(on_press=self.create_backup)
        btn_layout.add_widget(create_btn)

        info_btn = Button(text="Backup Info Dikhayein")
        info_btn.bind(on_press=self.backup_info)
        btn_layout.add_widget(info_btn)

        share_btn = Button(text="Bluetooth Se Share Karein")
        share_btn.bind(on_press=self.share_backup)
        btn_layout.add_widget(share_btn)

        restore_btn = Button(text="Backup Restore Karein")
        restore_btn.bind(on_press=self.restore_backup)
        btn_layout.add_widget(restore_btn)

        layout.add_widget(btn_layout)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def create_backup(self, instance):
        try:
            result = pen_drive_backup.create_backup()
            if result.get('success'):
                msg = f"Backup ban gaya: {result.get('backup_path', '')}\nSize: {result.get('backup_size_mb', 0)} MB\nFiles: {result.get('files_count', 0)}"
                self.status_label.text = msg
            else:
                self.status_label.text = result.get('message', "Backup nahi ban saka.")
        except Exception as e:
            logger.error(f"Failed to create backup: {e}", feature="ui_backup")
            self.status_label.text = "Error aaya hai."

    def backup_info(self, instance):
        try:
            info = pen_drive_backup.get_backup_status()
            msg = f"Backup maujood: {info.get('backup_exists', False)}\nSize: {info.get('backup_size_mb', 0)} MB\nShare kar sakte hain: {info.get('can_share', False)}"
            self.status_label.text = msg
        except Exception as e:
            logger.error(f"Failed to get backup info: {e}", feature="ui_backup")
            self.status_label.text = "Error aaya hai."

    def share_backup(self, instance):
        try:
            backup_path = "backup/jarvis_backup.zip"
            result = pen_drive_backup.share_via_bluetooth(backup_path)
            self.status_label.text = result.get('message', "Share result unavailable.")
        except Exception as e:
            logger.error(f"Failed to share backup: {e}", feature="ui_backup")
            self.status_label.text = "Error aaya hai."

    def restore_backup(self, instance):
        try:
            backup_path = "backup/jarvis_backup.zip"
            result = pen_drive_backup.restore_from_backup(backup_path)
            self.status_label.text = result.get('message', "Restore result unavailable.")
        except Exception as e:
            logger.error(f"Failed to restore backup: {e}", feature="ui_backup")
            self.status_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
