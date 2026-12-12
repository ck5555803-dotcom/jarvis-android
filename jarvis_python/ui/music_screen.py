"""
Music Player Screen (Feature 17)
Music from user's library with shuffle and mood mode
"""

import os
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from services.music_player import music_player
from utils.logger import logger


class MusicScreen(Screen):
    """Music player screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'music'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Music Player", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        desc = Label(
            text="Apni music library se gaane bajayein. Shuffle aur mood mode available hai.",
            size_hint_y=None, height=dp(50)
        )
        layout.add_widget(desc)

        self.folder_input = TextInput(
            hint_text="Music folder path likhein...",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.folder_input)

        set_folder_btn = Button(text="Music Folder Set Karein", size_hint_y=None, height=dp(50))
        set_folder_btn.bind(on_press=self.set_folder)
        layout.add_widget(set_folder_btn)

        self.status_label = Label(text="", size_hint_y=None, height=dp(40))
        layout.add_widget(self.status_label)

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))

        play_btn = Button(text="Play")
        play_btn.bind(on_press=self.play_music)
        btn_layout.add_widget(play_btn)

        stop_btn = Button(text="Stop")
        stop_btn.bind(on_press=self.stop_music)
        btn_layout.add_widget(stop_btn)

        shuffle_btn = Button(text="Shuffle")
        shuffle_btn.bind(on_press=self.toggle_shuffle)
        btn_layout.add_widget(shuffle_btn)

        layout.add_widget(btn_layout)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def set_folder(self, instance):
        try:
            folder_path = self.folder_input.text.strip()
            if not folder_path:
                self.status_label.text = "Please folder path likhein."
                return
            result = music_player.set_music_folder(folder_path)
            if result:
                self.status_label.text = f"Music folder set ho gaya. {len(music_player.music_files)} gaane mile."
            else:
                self.status_label.text = "Folder nahi mila ya invalid path hai."
        except Exception as e:
            logger.error(f"Failed to set music folder: {e}", feature="ui_music")
            self.status_label.text = "Error aaya hai."

    def play_music(self, instance):
        try:
            result = music_player.play()
            if result:
                self.status_label.text = f"Playing: {os.path.basename(music_player.current_song) if music_player.current_song else 'music'}"
            else:
                self.status_label.text = "Koi gaana nahi mila. Pehle folder set karein."
        except Exception as e:
            logger.error(f"Failed to play music: {e}", feature="ui_music")
            self.status_label.text = "Error aaya hai."

    def stop_music(self, instance):
        try:
            music_player.stop()
            self.status_label.text = "Music band ho gaya."
        except Exception as e:
            logger.error(f"Failed to stop music: {e}", feature="ui_music")
            self.status_label.text = "Error aaya hai."

    def toggle_shuffle(self, instance):
        try:
            music_player.toggle_shuffle()
            self.status_label.text = f"Shuffle: {'ON' if music_player.shuffle_mode else 'OFF'}"
        except Exception as e:
            logger.error(f"Failed to toggle shuffle: {e}", feature="ui_music")
            self.status_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
