class SiriIcon:
    def __init__(self):
        self.color = (1, 0.85, 0, 1)  # yellow
        self.dragging = False
        self.size = 48

    def on_touch_down(self, x, y):
        self.dragging = True
        self.size = 64
        return True

    def on_touch_move(self, x, y):
        if self.dragging:
            pass

    def on_touch_up(self, x, y):
        self.dragging = False
        self.size = 48

    def show(self):
        pass

    def hide(self):
        pass