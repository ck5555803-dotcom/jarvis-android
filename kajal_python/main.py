from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label

class Wallet:
    def __init__(self):
        self.jarvis_money = 0.0
        self.user_money = 0.0
        self.pending = []

    def add_earning(self, amount, currency="INR", source=""):
        half = amount / 2
        self.jarvis_money += half
        self.user_money += half
        return {"jarvis": half, "user": half}

    def convert_to_inr(self, amount, currency, charge):
        return amount - charge

class KajalChat(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.wallet = Wallet()
        self.history = Label(text="Kajal ready (chat only).", size_hint_y=0.8)
        self.add_widget(self.history)
        self.input = TextInput(hint_text="Type...", size_hint_y=0.1)
        self.add_widget(self.input)
        btn = Button(text="Send", size_hint_y=0.1)
        btn.bind(on_press=self.on_send)
        self.add_widget(btn)

    def on_send(self, *_):
        msg = self.input.text.strip()
        if not msg:
            return
        self.history.text += "\nYou: " + msg
        self.history.text += "\nKajal: (legal earning assistant placeholder)"
        self.input.text = ""

class KajalApp(App):
    def build(self):
        return KajalChat()

if __name__ == "__main__":
    KajalApp().run()