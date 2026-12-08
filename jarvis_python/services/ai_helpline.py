import os, json

AGENTS = ["DeepSeek Free", "Gemini Free (gemini-2.5-flash)", "Nemotron Free", "Qwen Free"]
SUGG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "ai_suggestions.json")

class AIHelpline:
    def __init__(self, path=SUGG_PATH):
        self.path = os.path.abspath(path)
        self.current = None

    def _save(self, data):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _clear(self):
        self._save({})
        self.current = None

    def ask(self, error_text, feature_name, data_ok=True):
        if not data_ok:
            return "data limit: ask user first"
        # privacy guard: only error text + feature name
        payload = {"error": error_text, "feature": feature_name}
        for agent in AGENTS:
            suggestion = {"agent": agent, "suggestion": "placeholder", "step": 1}
            self.current = suggestion
            self._save(suggestion)
            # simulate follow; on success clear
            self._clear()
            return "solved by " + agent
        return "no agent solved"