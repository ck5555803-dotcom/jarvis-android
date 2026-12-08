import os, json, time, traceback

LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "debug_log.json")

class DebugLog:
    def __init__(self, path=LOG_PATH):
        self.path = os.path.abspath(path)
        self.entries = []
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    self.entries = json.load(f)
        except Exception:
            self.entries = []

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def record(self, feature, reason, detail=""):
        self.entries.append({"t": time.time(), "feature": feature, "reason": reason, "detail": detail})
        self.save()

class SelfHeal:
    def __init__(self):
        self.log = DebugLog()
        self.status = {}

    def catch(self, feature, fn, *a, **k):
        for i in range(3):
            try:
                r = fn(*a, **k)
                self.status[feature] = "ok"
                return r
            except Exception as e:
                self.log.record(feature, "retry " + str(i+1), str(e))
                time.sleep(2)
        self.status[feature] = "failed"
        self.log.record(feature, "safe-mode", "disabled after 3 fails")
        return None

    def doctor_report(self):
        return self.status