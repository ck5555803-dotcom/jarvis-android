"""
Kivy App Launcher
Main Jarvis Kivy application - screen wiring only.
Screens live in chat_screen.py, doctor_kivy.py, settings_kivy.py,
and new feature screens.
"""

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from kivy.core.window import Window

from core.jarvis import jarvis
from ui.chat_screen import ChatScreen
from ui.doctor_kivy import DoctorKivyScreen
from ui.settings_kivy import SettingsKivyScreen
from ui.feature_request_screen import FeatureRequestScreen
from ui.backup_screen import BackupScreen
from ui.translator_screen import TranslatorScreen
from ui.music_screen import MusicScreen
from ui.news_screen import NewsScreen
from ui.maps_screen import MapsScreen
from ui.bluetooth_chat_screen import BluetoothChatScreen
from ui.kajal_screen import KajalScreen
from ui.emergency_screen import EmergencyScreen
from ui.survival_screen import SurvivalScreen
from ui.chat_analysis_screen import ChatAnalysisScreen
from ui.chat_history_list_screen import ChatHistoryListScreen
from ui.offline_maps_screen import OfflineMapsScreen
from ui.debug_screen import DebugScreen
from ui.contacts_screen import ContactsScreen
from ui.sms_screen import SMSScreen
from ui.personal_assistant_screen import PersonalAssistantScreen
from ui.file_manager_screen import FileManagerScreen
from utils.logger import logger


class JarvisApp(App):
    """Main Jarvis Kivy Application"""

    def build(self):
        """Build the app"""
        Window.clearcolor = (0.1, 0.1, 0.15, 1)

        sm = ScreenManager()
        sm.add_widget(ChatScreen())
        sm.add_widget(DoctorKivyScreen())
        sm.add_widget(SettingsKivyScreen())
        sm.add_widget(FeatureRequestScreen())
        sm.add_widget(BackupScreen())
        sm.add_widget(TranslatorScreen())
        sm.add_widget(MusicScreen())
        sm.add_widget(NewsScreen())
        sm.add_widget(MapsScreen())
        sm.add_widget(BluetoothChatScreen())
        sm.add_widget(KajalScreen())
        sm.add_widget(EmergencyScreen())
        sm.add_widget(SurvivalScreen())
        sm.add_widget(ChatAnalysisScreen())
        sm.add_widget(ChatHistoryListScreen())
        sm.add_widget(OfflineMapsScreen())
sm.add_widget(DebugScreen())
sm.add_widget(ContactsScreen())
sm.add_widget(SMSScreen())
sm.add_widget(PersonalAssistantScreen())
sm.add_widget(FileManagerScreen())
sm.add_widget(ContactsScreen())
sm.add_widget(SMSScreen())
sm.add_widget(PersonalAssistantScreen())
sm.add_widget(FileManagerScreen())

        jarvis.initialize()

        return sm

    def on_start(self):
        """Called when app starts"""
        logger.info("Jarvis App started", feature="jarvis_app")

    def on_stop(self):
        """Called when app stops"""
        jarvis.stop()
        logger.info("Jarvis App stopped", feature="jarvis_app")
