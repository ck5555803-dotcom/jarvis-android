import os, json, time

class ChatHistory:
    def __init__(self, path):
        self.path = path
        self.sessions = []
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    self.sessions = json.load(f)
        except Exception:
            self.sessions = []

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.sessions, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("history save error", e)

    def new_session(self):
        s = {"id": int(time.time()), "msgs": []}
        self.sessions.append(s)
        self.save()
        return s

    def add(self, session_id, role, text):
        for s in self.sessions:
            if s["id"] == session_id:
                s["msgs"].append({"role": role, "text": text, "t": time.time()})
                self.save()
                return
        self.new_session()
        self.add(session_id, role, text)

    def analyze(self, session_id):
        for s in self.sessions:
            if s["id"] == session_id:
                return "Messages: " + str(len(s["msgs"]))
        return "No session"