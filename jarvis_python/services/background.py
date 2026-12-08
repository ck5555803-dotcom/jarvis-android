class BackgroundService:
    def __init__(self):
        self.running = False

    def start(self):
        try:
            self.running = True
            # Android ForegroundService creation placeholder (Phase 8.2)
            return "started"
        except Exception as e:
            return str(e)

    def stop(self):
        self.running = False
        return "stopped"

    def on_recent_clear(self):
        # swipe-up recent clear -> stop, no auto-restart
        self.stop()
        return "stopped by user"

    def minimize(self):
        # keep running in background
        return "minimized, running"