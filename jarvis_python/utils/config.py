import os
import json

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
GUIDE_FILE = os.path.join(PROJECT_ROOT, "..", "guides.json")
MASTER_FOLDER = os.path.join(PROJECT_ROOT, "..", "master")

def load_guide(code_word=None):
    try:
        with open(GUIDE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception as e:
        return {"error": str(e)}

def master_path():
    return os.path.abspath(MASTER_FOLDER)

def ensure_dirs():
    for d in ["data", "logs", "cache"]:
        p = os.path.join(PROJECT_ROOT, d)
        os.makedirs(p, exist_ok=True)