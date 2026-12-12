"""
Playlist Info Mixin
Playlist display aur add/remove helpers (music_player.py se split).
"""

import os
from typing import Dict, Any, List
from utils.logger import logger


class PlaylistInfoMixin:
    """Playlist info methods MusicPlayer ke liye."""

    def get_current_song_info(self) -> Dict[str, Any]:
        """Get current song information"""
        if not self.current_song:
            return {
                "title": "No song",
                "artist": "Unknown",
                "path": "",
                "playing": False
            }

        return {
            "title": os.path.splitext(os.path.basename(self.current_song))[0],
            "artist": "Unknown",
            "path": self.current_song,
            "playing": self.is_playing,
            "paused": self.is_paused,
            "position": self.playback_position
        }

    def get_playlist(self) -> List[Dict[str, Any]]:
        """Get full playlist"""
        playlist_info = []
        for i, song_path in enumerate(self.playlist):
            playlist_info.append({
                "index": i,
                "title": os.path.splitext(os.path.basename(song_path))[0],
                "path": song_path,
                "is_current": i == self.current_index,
                "is_playing": self.is_playing and i == self.current_index
            })
        return playlist_info

    def add_to_playlist(self, song_path: str) -> bool:
        """Add song to playlist"""
        try:
            if song_path not in self.playlist:
                self.playlist.append(song_path)
            return True
        except Exception as e:
            logger.error(f"Failed to add to playlist: {e}", feature="music_player")
            return False

    def remove_from_playlist(self, song_path: str) -> bool:
        """Remove song from playlist"""
        try:
            if song_path in self.playlist:
                self.playlist.remove(song_path)
                if self.current_song == song_path:
                    self.stop()
            return True
        except Exception as e:
            logger.error(f"Failed to remove from playlist: {e}", feature="music_player")
            return False
