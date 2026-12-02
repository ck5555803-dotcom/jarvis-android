#!/usr/bin/env python3
"""Bluetooth Chat Screen - Device discovery, chat, conference"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.list import OneLineListItem, MDList, TwoLineListItem
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
import logging

logger = logging.getLogger(__name__)


class BluetoothChatScreen(Screen):
    """Bluetooth P2P chat screen"""
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.dialog = None
        self.discovery = None
        self.chat = None
        self.mesh = None
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        toolbar = MDTopAppBar(
            title="Bluetooth Chat",
            elevation=4,
            md_bg_color=(1, 0.8, 0, 1),
            specific_text_color=(0, 0, 0, 1),
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            right_action_items=[["bluetooth", lambda x: self.toggle_bt()]],
        )
        layout.add_widget(toolbar)
        
        # Device list area
        self.device_list = MDList()
        device_scroll = ScrollView(size_hint_y=0.4)
        device_scroll.add_widget(self.device_list)
        layout.add_widget(device_scroll)
        
        # Chat messages area
        self.chat_list = MDList()
        chat_scroll = ScrollView(size_hint_y=0.4)
        chat_scroll.add_widget(self.chat_list)
        layout.add_widget(chat_scroll)
        
        # Input area
        input_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, padding=10, spacing=10)
        self.msg_input = MDTextField(hint_text="Type message...", size_hint_x=0.7)
        self.msg_input.bind(on_text_validate=self.send_message)
        input_layout.add_widget(self.msg_input)
        send_btn = MDRaisedButton(text="Send", size_hint_x=0.3, on_release=self.send_message)
        input_layout.add_widget(send_btn)
        layout.add_widget(input_layout)
        
        # Control buttons
        ctrl_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, padding=10, spacing=10)
        scan_btn = MDRaisedButton(text="Scan", size_hint_x=0.33, on_release=lambda x: self.start_scan())
        server_btn = MDRaisedButton(text="Host", size_hint_x=0.33, on_release=lambda x: self.start_server())
        bt_audio_btn = MDRaisedButton(text="BT Audio", size_hint_x=0.34, on_release=lambda x: self.toggle_bt_audio())
        ctrl_layout.add_widget(scan_btn)
        ctrl_layout.add_widget(server_btn)
        ctrl_layout.add_widget(bt_audio_btn)
        layout.add_widget(ctrl_layout)
        
        self.add_widget(layout)
        self._init_bluetooth()
    
    def _init_bluetooth(self):
        from jarvis.bluetooth.discovery import BluetoothDiscovery
        from jarvis.bluetooth.chat import BluetoothChat
        from jarvis.bluetooth.mesh import BluetoothMesh
        from jarvis.bluetooth.audio import BluetoothAudio
        
        self.discovery = BluetoothDiscovery()
        self.discovery.init()
        self.chat = BluetoothChat()
        self.mesh = BluetoothMesh()
        self.bt_audio = BluetoothAudio()
        self.bt_audio.init()
    
    def toggle_bt(self):
        if self.discovery and not self.discovery.is_enabled():
            self.discovery.enable()
            self.show_toast("Bluetooth enabled")
        else:
            self.show_toast("Bluetooth already enabled")
    
    def start_scan(self):
        self.device_list.clear_widgets()
        if self.discovery:
            self.discovery.start_discovery(self._on_device_found)
            # Show paired devices
            for dev in self.discovery.get_paired_devices():
                item = TwoLineListItem(
                    text=dev['name'],
                    secondary_text=f"{dev['address']} (Paired)",
                    on_release=lambda x, addr=dev['address']: self.connect_to(addr)
                )
                self.device_list.add_widget(item)
            self.show_toast("Scanning...")
    
    def _on_device_found(self, device):
        item = TwoLineListItem(
            text=device.get('name', 'Unknown'),
            secondary_text=device.get('address', ''),
            on_release=lambda x, addr=device.get('address'): self.connect_to(addr)
        )
        self.device_list.add_widget(item)
    
    def connect_to(self, address):
        if self.chat and self.chat.connect_to_device(address):
            self.show_toast(f"Connected to {address}")
            self.mesh.add_peer(address, self.chat)
    
    def start_server(self):
        if self.chat and self.chat.start_server():
            self.show_toast("Hosting - waiting for connections")
    
    def send_message(self, instance=None):
        text = self.msg_input.text.strip()
        if not text:
            return
        self.msg_input.text = ""
        
        # Add to local chat
        item = OneLineListItem(text=f"You: {text}")
        self.chat_list.add_widget(item)
        
        # Send via mesh (broadcast to all peers)
        if self.mesh:
            self.mesh.broadcast(text)
        elif self.chat:
            self.chat.send_message(text)
    
    def toggle_bt_audio(self):
        if self.bt_audio.is_bt_audio:
            self.bt_audio.route_to_speaker()
            self.show_toast("Audio: Speaker")
        else:
            self.bt_audio.route_to_bluetooth()
            self.show_toast("Audio: Bluetooth")
    
    def go_back(self):
        if self.chat:
            self.chat.disconnect()
        if self.mesh:
            self.mesh.disconnect_all()
        if self.discovery:
            self.discovery.stop_discovery()
        self.app.root.current = 'chat'
    
    def show_toast(self, message):
        from kivymd.toast import toast
        toast(message)