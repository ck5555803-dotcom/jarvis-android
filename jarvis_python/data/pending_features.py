import os, json

PATH = os.path.join(os.path.dirname(__file__), "pending_features.json")

class PendingFeatures:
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
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def add(self, name, problem, fails, error):
        self.items.append({"name": name, "problem": problem, "fails": fails, "error": error})
        self.save()

    def list_pending(self):
        return self.items