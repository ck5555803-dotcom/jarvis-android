import os, json, time, datetime

PATH = os.path.join(os.path.dirname(__file__), "..", "data", "data_usage.json")

class DataLimit:
    def __init__(self, path=PATH):
        self.path = os.path.abspath(path)
        self.state = {"date": None, "jarvis": 0, "kajal": 0, "limit_jarvis": 1024, "limit_kajal": 512}
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    self.state = json.load(f)
        except Exception:
            pass
        self._reset_if_new_day()

    def _reset_if_new_day(self):
        today = datetime.date.today().isoformat()
        if self.state.get("date") != today:
            self.state["date"] = today
            self.state["jarvis"] = 0
            self.state["kajal"] = 0
            self._save()

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.state, f, indent=2)
        except Exception:
            pass

    def add(self, app, mb):
        self._reset_if_new_day()
        self.state[app] = self.state.get(app, 0) + mb
        self._save()
        return self.status(app)

    def status(self, app):
        used = self.state.get(app, 0)
        limit = self.state.get("limit_" + app, 1024)
        pct = (used / limit * 100) if limit else 0
        return {"used": used, "limit": limit, "pct": pct, "warn": pct >= 80, "block": pct >= 100}

    def set_limit(self, app, mb):
        self.state["limit_" + app] = mb
        self._save()