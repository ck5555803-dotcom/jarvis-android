"""
UI Pages Module
Logic screens (main_screen, doctor_screen, settings_screen, debug_page)
aur Kivy screens (chat_screen, doctor_kivy, settings_kivy) + JarvisApp.
"""

from .main_screen import MainScreen
from .settings_screen import SettingsScreen
from .doctor_screen import DoctorScreen
from .debug_page import DebugPage
from .chat_screen import ChatScreen
from .doctor_kivy import DoctorKivyScreen
from .settings_kivy import SettingsKivyScreen
from .kivy_app import JarvisApp

__all__ = [
    'MainScreen', 'SettingsScreen', 'DoctorScreen', 'DebugPage',
    'ChatScreen', 'DoctorKivyScreen', 'SettingsKivyScreen', 'JarvisApp',
]
