"""
Jarvis Background Service Entrypoint (Part 5)
Ye file ALAG process me chalti hai (p4a PythonService).
Yahan Kivy App bilkul nahi — sirf halka sa keep-alive loop.
Rule: status 'running' jab tak chalti hai; STOP / swipe-up par
status 'stopped' hote hi loop khatam (sticky NAHI — dobara auto-start nahi).
"""

import json
import os
import time


def _status_candidates():
    here = os.path.dirname(os.path.abspath(__file__))
    return [
        "data/service_status.json",
        os.path.join(here, "..", "data", "service_status.json"),
        os.path.join(here, "..", "..", "data", "service_status.json"),
    ]


def _should_run() -> bool:
    """Status file 'running' bolegi tabhi aage badho; file na mile to ruko"""
    for path in _status_candidates():
        try:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return data.get("status") == "running"
        except Exception:
            continue
    return False


def _stop_self():
    """Service ko khud band karo (best effort, sirf Android par)"""
    try:
        from jnius import autoclass
        from android.config import SERVICE_CLASS_NAME
        service = autoclass(SERVICE_CLASS_NAME).mService
        if service is not None:
            service.stopSelf()
    except Exception:
        pass


def main():
    while _should_run():
        time.sleep(2)
    _stop_self()


if __name__ == "__main__":
    main()
