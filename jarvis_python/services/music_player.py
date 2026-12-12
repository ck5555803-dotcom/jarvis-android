"""
Music Player Module
Music from user's library with shuffle and mood mode
Part of feature: Music (feature 17)
"""

import os
import json
import random
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from config.settings import settings
from services.playlist_info import PlaylistInfoMixin


class MusicPlayer(PlaylistInfoMixin):
    """Manages music playback from user's library"""

    def __init__(self):
        self.music_folder = None
        self.music_files = []
        self.current_song = None
        self.is_playing = False
        self.is_paused = False
        self.shuffle_mode = False
        self.mood_mode = None
        self.volume = 0.7
        self.playback_position = 0
        self.playlist = []
        self.current_index = 0

    def set_music_folder(self, folder_path: str) -> bool:
        """Set music folder"""
        try:
            if not os.path.exists(folder_path):
                return False

            self.music_folder = folder_path
            self.scan_music_files()
            settings.set('music_folder', folder_path)
            logger.info(f"Music folder set: {folder_path} ({len(self.music_files)} songs)", feature="music_player")
            return True
        except Exception as e:
            logger.error(f"Failed to set music folder: {e}", feature="music_player")
            return False

    def scan_music_files(self) -> List[str]:
        """Scan music folder for audio files"""
        try:
            self.music_files = []
            audio_extensions = ['.mp3', '.wav', '.ogg', '.m4a', '.aac', '.flac']

            if self.music_folder and os.path.exists(self.music_folder):
                for root, dirs, files in os.walk(self.music_folder):
                    for file in files:
                        ext = os.path.splitext(file)[1].lower()
                        if ext in audio_extensions:
                            self.music_files.append(os.path.join(root, file))

            self.playlist = self.music_files.copy()
            self.current_index = 0
            return self.music_files
        except Exception as e:
            logger.error(f"Failed to scan music files: {e}", feature="music_player")
            return []

    def choose_subfolder(self, subfolder_name: str) -> bool:
        """Choose a subfolder for music (for shuffle)"""
        try:
            if not self.music_folder:
                return False

            subfolder_path = os.path.join(self.music_folder, subfolder_name)
            if not os.path.exists(subfolder_path):
                return False

            old_folder = self.music_folder
            self.music_folder = subfolder_path
            self.scan_music_files()

            logger.info(f"Music subfolder selected: {subfolder_name}", feature="music_player")
            return True
        except Exception as e:
            logger.error(f"Failed to choose subfolder: {e}", feature="music_player")
            return False

    def get_subfolders(self) -> List[str]:
        """Get list of subfolders in music folder"""
        try:
            if not self.music_folder or not os.path.exists(self.music_folder):
                return []

            subfolders = []
            for item in os.listdir(self.music_folder):
                item_path = os.path.join(self.music_folder, item)
                if os.path.isdir(item_path):
                    subfolders.append(item)

            return subfolders
        except Exception as e:
            logger.error(f"Failed to get subfolders: {e}", feature="music_player")
            return []

    def play(self, song_path: str = None) -> bool:
        """Play a song"""
        try:
            if song_path:
                self.current_song = song_path
                if song_path in self.playlist:
                    self.current_index = self.playlist.index(song_path)

            if not self.current_song and self.playlist:
                self.current_song = self.playlist[0]
                self.current_index = 0

            if not self.current_song:
                return False

            self.is_playing = True
            self.is_paused = False
            self.playback_position = 0

            logger.info(f"Playing: {os.path.basename(self.current_song)}", feature="music_player")
            return True
        except Exception as e:
            logger.error(f"Failed to play: {e}", feature="music_player")
            return False

    def pause(self) -> bool:
        """Pause playback"""
        try:
            if self.is_playing:
                self.is_paused = True
                logger.info("Music paused", feature="music_player")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to pause: {e}", feature="music_player")
            return False

    def resume(self) -> bool:
        """Resume playback"""
        try:
            if self.is_paused:
                self.is_paused = False
                logger.info("Music resumed", feature="music_player")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to resume: {e}", feature="music_player")
            return False

    def stop(self) -> bool:
        """Stop playback"""
        try:
            self.is_playing = False
            self.is_paused = False
            self.playback_position = 0
            logger.info("Music stopped", feature="music_player")
            return True
        except Exception as e:
            logger.error(f"Failed to stop: {e}", feature="music_player")
            return False

    def next_song(self) -> bool:
        """Play next song"""
        try:
            if not self.playlist:
                return False

            if self.shuffle_mode:
                self.current_index = random.randint(0, len(self.playlist) - 1)
            else:
                self.current_index = (self.current_index + 1) % len(self.playlist)

            self.current_song = self.playlist[self.current_index]
            self.playback_position = 0
            self.is_playing = True
            self.is_paused = False

            logger.info(f"Next song: {os.path.basename(self.current_song)}", feature="music_player")
            return True
        except Exception as e:
            logger.error(f"Failed to play next: {e}", feature="music_player")
            return False

    def previous_song(self) -> bool:
        """Play previous song"""
        try:
            if not self.playlist:
                return False

            self.current_index = (self.current_index - 1) % len(self.playlist)
            self.current_song = self.playlist[self.current_index]
            self.playback_position = 0
            self.is_playing = True
            self.is_paused = False

            logger.info(f"Previous song: {os.path.basename(self.current_song)}", feature="music_player")
            return True
        except Exception as e:
            logger.error(f"Failed to play previous: {e}", feature="music_player")
            return False

    def toggle_shuffle(self) -> bool:
        """Toggle shuffle mode"""
        try:
            self.shuffle_mode = not self.shuffle_mode
            logger.info(f"Shuffle mode: {'ON' if self.shuffle_mode else 'OFF'}", feature="music_player")
            return self.shuffle_mode
        except Exception as e:
            logger.error(f"Failed to toggle shuffle: {e}", feature="music_player")
            return False

    def set_mood(self, mood: str) -> bool:
        """Set mood mode for music selection"""
        try:
            valid_moods = ["happy", "sad", "relax", "energetic", "romantic", "focus"]
            if mood not in valid_moods and mood is not None:
                return False

            self.mood_mode = mood
            logger.info(f"Mood mode set: {mood}", feature="music_player")
            return True
        except Exception as e:
            logger.error(f"Failed to set mood: {e}", feature="music_player")
            return False

    def set_volume(self, volume: float) -> bool:
        """Set volume (0.0 to 1.0)"""
        try:
            if volume < 0.0 or volume > 1.0:
                return False

            self.volume = volume
            logger.info(f"Volume set to: {volume}", feature="music_player")
            return True
        except Exception as e:
            logger.error(f"Failed to set volume: {e}", feature="music_player")
            return False

    def get_status(self) -> Dict[str, Any]:
        """Get music player status"""
        return {
            "music_folder": self.music_folder,
            "song_count": len(self.music_files),
            "is_playing": self.is_playing,
            "is_paused": self.is_paused,
            "shuffle_mode": self.shuffle_mode,
            "mood_mode": self.mood_mode,
            "volume": self.volume,
            "current_song": self.get_current_song_info()
        }

# Global music player instance
music_player = MusicPlayer()