import os, json, time

PATH = os.path.join(os.path.dirname(__file__), "feature_requests.json")

class FeatureRequests:
    def __init__(self, path=PATH):
        self.path = os.path.abspath(path)
        self.items = []
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    self.items = json.load(f)
        except Exception:
            self.items = []

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def add(self, text, sector="jarvis"):
        self.items.append({"t": time.time(), "text": text, "sector": sector, "status": "pending"})
        self.save()
        return "Feature request save ho gaya, main ispe kaam kar raha hun"
