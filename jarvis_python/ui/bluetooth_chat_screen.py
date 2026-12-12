"""
Bluetooth Chat Screen (Feature 52)
Bluetooth-based peer-to-peer chat when towers are destroyed
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from services.bluetooth_chat import bluetooth_chat
from utils.logger import logger


class BluetoothChatScreen(Screen):
    """Bluetooth chat screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'bluetooth_chat'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Bluetooth Chat", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        desc = Label(
            text="Bluetooth se doston se chat karein. Towers destroy ho jayein toh bhi kaam karega.",
            size_hint_y=None, height=dp(50)
        )
        layout.add_widget(desc)

        self.status_label = Label(text="", size_hint_y=None, height=dp(40))
        layout.add_widget(self.status_label)

        btn_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(160), spacing=dp(10))

        enable_btn = Button(text="Bluetooth ON Karein")
        enable_btn.bind(on_press=self.enable_bluetooth)
        btn_layout.add_widget(enable_btn)

        scan_btn = Button(text="Devices Scan Karein")
        scan_btn.bind(on_press=self.scan_devices)
        btn_layout.add_widget(scan_btn)

        conference_btn = Button(text="Conference Mode")
        conference_btn.bind(on_press=self.conference_mode)
        btn_layout.add_widget(conference_btn)

        disable_btn = Button(text="Bluetooth OFF Karein")
        disable_btn.bind(on_press=self.disable_bluetooth)
        btn_layout.add_widget(disable_btn)

        layout.add_widget(btn_layout)

        self.chat_input = TextInput(
            hint_text="Message likhein...",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.chat_input)

        send_btn = Button(text="Send", size_hint_y=None, height=dp(50))
        send_btn.bind(on_press=self.send_message)
        layout.add_widget(send_btn)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def enable_bluetooth(self, instance):
        try:
            bluetooth_chat.enable_bluetooth()
            self.status_label.text = "Bluetooth ON ho gaya."
        except Exception as e:
            logger.error(f"Failed to enable bluetooth: {e}", feature="ui_bluetooth_chat")
            self.status_label.text = "Error aaya hai."

    def disable_bluetooth(self, instance):
        try:
            bluetooth_chat.disable_bluetooth()
            self.status_label.text = "Bluetooth OFF ho gaya."
        except Exception as e:
            logger.error(f"Failed to disable bluetooth: {e}", feature="ui_bluetooth_chat")
            self.status_label.text = "Error aaya hai."

    def scan_devices(self, instance):
        try:
            devices = bluetooth_chat.scan_devices()
            if devices:
                self.status_label.text = f"Mile devices: {len(devices)}"
            else:
                self.status_label.text = "Koi device nahi mila."
        except Exception as e:
            logger.error(f"Failed to scan devices: {e}", feature="ui_bluetooth_chat")
            self.status_label.text = "Error aaya hai."

    def conference_mode(self, instance):
        try:
            bluetooth_chat.conference_mode = not bluetooth_chat.conference_mode
            self.status_label.text = f"Conference: {'ON' if bluetooth_chat.conference_mode else 'OFF'}"
        except Exception as e:
            logger.error(f"Failed to toggle conference: {e}", feature="ui_bluetooth_chat")
            self.status_label.text = "Error aaya hai."

    def send_message(self, instance):
        try:
            msg = self.chat_input.text.strip()
            if not msg:
                self.status_label.text = "Please message likhein."
                return
            bluetooth_chat.chat_messages.append({"text": msg, "sender": "me", "time": "now"})
            self.chat_input.text = ""
            self.status_label.text = "Message bheja gaya."
        except Exception as e:
            logger.error(f"Failed to send message: {e}", feature="ui_bluetooth_chat")
            self.status_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
