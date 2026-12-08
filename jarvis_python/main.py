import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.core.window import Window

from services.voice import VoiceService
from services.self_heal import SelfHeal
from ai.brain import Brain
from data.memory import Memory
from data.data_usage import DataUsage
from data.feature_requests import FeatureRequests
from utils.config import ensure_dirs
from ui.pages import DoctorPage, KajalPage, DataLimitPage

class ChatWindow(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        ensure_dirs()
        self.heal = SelfHeal()
        self.voice = VoiceService()
        self.brain = Brain(guide_path=os.path.join(os.path.dirname(__file__), "..", "guides.json"))
        self.memory = Memory(os.path.join(os.path.dirname(__file__), "data", "memory.json"))
        self.data_usage = DataUsage(os.path.join(os.path.dirname(__file__), "data", "data_usage.json"))
        self.feature_requests = FeatureRequests(os.path.join(os.path.dirname(__file__), "data", "feature_requests.json"))

        self.title = Label(text="Jarvis", size_hint_y=0.08, font_size=22, bold=True)
        self.add_widget(self.title)

        self.content = BoxLayout(orientation="vertical", size_hint_y=0.82)
        self.chat_view = BoxLayout(orientation="vertical")
        self.history = Label(text="Jarvis ready.", size_hint_y=0.7)
        self.chat_view.add_widget(self.history)
        self.input = TextInput(hint_text="Type message...", size_hint_y=0.15)
        self.chat_view.add_widget(self.input)
        row = BoxLayout(size_hint_y=0.15)
        btn = Button(text="Send")
        btn.bind(on_press=self.on_send)
        row.add_widget(btn)
        vbtn = Button(text="Voice")
        vbtn.bind(on_press=self.on_voice)
        row.add_widget(vbtn)
        self.chat_view.add_widget(row)
        self.content.add_widget(self.chat_view)
        self.add_widget(self.content)

        nav = BoxLayout(size_hint_y=0.1)
        for t, cb in [("Home", self.show_home), ("Doctor", self.show_doctor), ("Kajal", self.show_kajal), ("Data Limit", self.show_data)]:
            b = Button(text=t)
            b.bind(on_press=cb)
            nav.add_widget(b)
        self.add_widget(nav)

    def _clear_content(self):
        self.content.clear_widgets()

    def show_home(self, *_):
        self._clear_content()
        self.content.add_widget(self.chat_view)

    def show_doctor(self, *_):
        self._clear_content()
        self.content.add_widget(DoctorPage())

    def show_kajal(self, *_):
        self._clear_content()
        self.content.add_widget(KajalPage())

    def show_data(self, *_):
        self._clear_content()
        self.content.add_widget(DataLimitPage())

    def on_send(self, *_):
        msg = self.input.text.strip()
        if not msg:
            return
        self.history.text += "\nYou: " + msg
        reply = self.brain.ask(msg)
        self.history.text += "\nJarvis: " + reply
        self.voice.speak(reply)
        self.input.text = ""

    def on_voice(self, *_):
        self.voice.start_listen(lambda m: None)
        self.history.text += "\n[Voice mode toggled]"

class JarvisApp(App):
    def build(self):
        Window.clearcolor = (0.05, 0.05, 0.1, 1)
        return ChatWindow()

if __name__ == "__main__":
    try:
        JarvisApp().run()
    except Exception as e:
        import traceback
        msg = "Ye error aaya hai:\n" + traceback.format_exc()
        print(msg)
        try:
            with open(os.path.join(os.path.dirname(__file__), "data", "crash.log"), "w", encoding="utf-8") as f:
                f.write(msg)
        except Exception:
            pass