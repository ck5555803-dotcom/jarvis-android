import os, random

class MusicPlayer:
    def __init__(self, folder):
        self.folder = folder
        self.tracks = []
        self._scan()

    def _scan(self):
        try:
            for root, _, files in os.walk(self.folder):
                for f in files:
                    if f.lower().endswith((".mp3", ".wav", ".ogg")):
                        self.tracks.append(os.path.join(root, f))
        except Exception:
            self.tracks = []

    def shuffle(self):
        random.shuffle(self.tracks)
        return self.tracks

    def mood(self, mood):
        return [t for t in self.tracks if mood.lower() in os.path.basename(t).lower()]