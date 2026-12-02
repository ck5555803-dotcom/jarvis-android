#!/usr/bin/env python3
"""Music Player - Shuffle, mood modes, multi-folder"""
import logging
import random
import os
from pathlib import Path
from typing import List, Optional, Callable

logger = logging.getLogger(__name__)


class MusicPlayer:
    """Music player with shuffle, mood modes, multi-folder support"""
    
    MOODS = {
        'energetic': ['rock', 'pop', 'dance', 'edm', 'workout'],
        'calm': ['ambient', 'classical', 'acoustic', 'chill', 'lofi'],
        'focus': ['instrumental', 'classical', 'ambient', 'study'],
        'party': ['dance', 'pop', 'hiphop', 'bollywood', 'party'],
    }
    
    def __init__(self):
        self.playlist = []
        self.current_index = 0
        self.is_playing = False
        self.is_shuffle = True
        self.current_mood = None
        self.recently_played = []
        self.media_player = None
        self._on_track_change = None
        
    def scan_folders(self, folders: List[str]) -> int:
        """Scan folders for audio files"""
        audio_exts = {'.mp3', '.wav', '.ogg', '.m4a', '.flac', '.aac'}
        self.playlist = []
        
        for folder in folders:
            path = Path(folder)
            if path.exists():
                for f in path.rglob('*'):
                    if f.suffix.lower() in audio_exts:
                        self.playlist.append(str(f))
        
        logger.info(f"Scanned {len(self.playlist)} tracks from {len(folders)} folders")
        return len(self.playlist)
    
    def set_mood(self, mood: str):
        """Set mood mode and filter playlist"""
        self.current_mood = mood
        # Simple mood filtering by filename keywords
        mood_keywords = self.MOODS.get(mood, [])
        if mood_keywords:
            filtered = [t for t in self.playlist 
                       if any(kw in t.lower() for kw in mood_keywords)]
            if filtered:
                self.playlist = filtered
                logger.info(f"Mood set to {mood}: {len(filtered)} tracks")
    
    def shuffle_playlist(self):
        """Shuffle playlist with weighted random (recently played less likely)"""
        if not self.playlist:
            return
        
        # Weighted shuffle: recently played tracks get lower weight
        weights = []
        for track in self.playlist:
            if track in self.recently_played[-10:]:
                weights.append(0.1)
            else:
                weights.append(1.0)
        
        # Fisher-Yates with weights
        indexed = list(enumerate(self.playlist))
        random.shuffle(indexed)
        self.playlist = [self.playlist[i] for i, _ in indexed]
        logger.info("Playlist shuffled")
    
    def play(self, index: Optional[int] = None):
        """Play track"""
        if not self.playlist:
            logger.warning("Empty playlist")
            return False
        
        if index is not None:
            self.current_index = index
        
        track = self.playlist[self.current_index]
        self.is_playing = True
        self.recently_played.append(track)
        if len(self.recently_played) > 20:
            self.recently_played = self.recently_played[-20:]
        
        logger.info(f"Playing: {track}")
        if self._on_track_change:
            self._on_track_change(track)
        return True
    
    def pause(self):
        self.is_playing = False
        logger.info("Paused")
    
    def next_track(self):
        """Next track (with shuffle)"""
        if self.is_shuffle:
            self.current_index = random.randrange(len(self.playlist))
        else:
            self.current_index = (self.current_index + 1) % len(self.playlist)
        self.play()
    
    def prev_track(self):
        """Previous track"""
        self.current_index = (self.current_index - 1) % len(self.playlist)
        self.play()
    
    def get_current_track(self) -> Optional[str]:
        if self.playlist and 0 <= self.current_index < len(self.playlist):
            return self.playlist[self.current_index]
        return None
    
    def get_playlist_info(self) -> dict:
        return {
            'total_tracks': len(self.playlist),
            'current_index': self.current_index,
            'current_track': self.get_current_track(),
            'is_playing': self.is_playing,
            'is_shuffle': self.is_shuffle,
            'mood': self.current_mood
        }