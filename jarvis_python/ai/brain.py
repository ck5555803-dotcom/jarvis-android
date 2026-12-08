import os, json

class Brain:
    def __init__(self, model_path=None, guide_path=None):
        self.model_path = model_path
        self.guide_path = guide_path
        self.model = None
        self.guide = {}
        self._load_guide()

    def _load_guide(self):
        try:
            if self.guide_path and os.path.exists(self.guide_path):
                with open(self.guide_path, "r", encoding="utf-8") as f:
                    self.guide = json.load(f)
        except Exception as e:
            self.guide = {"error": str(e)}

    def load_model(self):
        try:
            # llama.cpp binding guarded; actual load in Phase 3.2
            if self.model_path and os.path.exists(self.model_path):
                self.model = "loaded:" + os.path.basename(self.model_path)
            else:
                self.model = None
        except Exception as e:
            self.model = None
            return str(e)
        return "ok" if self.model else "no model"

    def ask(self, query):
        q = (query or "").strip().lower()
        # fact lookup from guide
        try:
            for g in self.guide.get("guides", []):
                if q in str(g).lower():
                    return "Pakka (guide): " + str(g)
        except Exception:
            pass
        if not self.model:
            return "Sir, mujhe ye pakka nahi pata, main check karke batata hun."
        return "Sir, model response placeholder for: " + query