import os, json, time

PATH = os.path.join(os.path.dirname(__file__), "data_usage.json")

class DataUsage:
    def __init__(self, path=PATH, daily_limit_mb=1024):
        self.path = os.path.abspath(path)
        self.daily_limit_mb = daily_limit_mb
        self.data = {"date": time.strftime("%Y-%m-%d"), "used_mb": 0.0, "limit_mb": daily_limit_mb}
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
        except Exception:
            self.data = {"date": time.strftime("%Y-%m-%d"), "used_mb": 0.0, "limit_mb": self.daily_limit_mb}
        self._reset_if_new_day()

    def _reset_if_new_day(self):
        today = time.strftime("%Y-%m-%d")
        if self.data.get("date") != today:
            self.data = {"date": today, "used_mb": 0.0, "limit_mb": self.data.get("limit_mb", self.daily_limit_mb)}
            self.save()

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def add(self, mb):
        self._reset_if_new_day()
        self.data["used_mb"] = round(self.data.get("used_mb", 0) + mb, 2)
        self.save()

    def percent(self):
        self._reset_if_new_day()
        lim = self.data.get("limit_mb", 1) or 1
        return min(100, int(self.data.get("used_mb", 0) / lim * 100))

    def remaining_mb(self):
        self._reset_if_new_day()
        return max(0, self.data.get("limit_mb", 0) - self.data.get("used_mb", 0))
