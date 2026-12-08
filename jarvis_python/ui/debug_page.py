from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button

class DebugPage(BoxLayout):
    def __init__(self, debug_log=None, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.debug_log = debug_log
        self.label = Label(text="Debug page ready.", size_hint_y=0.9)
        self.add_widget(self.label)
        btn = Button(text="Refresh", size_hint_y=0.1)
        btn.bind(on_press=self.refresh)
        self.add_widget(btn)

    def refresh(self, *_):
        entries = []
        try:
            entries = self.debug_log.entries if self.debug_log else []
        except Exception:
            entries = []
        self.label.text = "Entries: " + str(len(entries))