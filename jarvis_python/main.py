import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.core.window import Window

from services.voice import VoiceService
from ai.brain import Brain
from data.memory import Memory
from utils.config import ensure_dirs

class ChatWindow(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        ensure_dirs()
        self.voice = VoiceService()
        self.brain = Brain(guide_path=os.path.join(os.path.dirname(__file__), "..", "guides.json"))
        self.memory = Memory(os.path.join(os.path.dirname(__file__), "data", "memory.json"))
        self.history = Label(text="Jarvis ready.", size_hint_y=0.8)
        self.add_widget(self.history)
        self.input = TextInput(hint_text="Type message...", size_hint_y=0.1)
        self.add_widget(self.input)
        btn = Button(text="Send", size_hint_y=0.1)
        btn.bind(on_press=self.on_send)
        self.add_widget(btn)
        self.voice_btn = Button(text="Voice Mode", size_hint_y=0.1)
        self.voice_btn.bind(on_press=self.on_voice)
        self.add_widget(self.voice_btn)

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
    JarvisApp().run()