"""
Kajal Chat Screen (Part 12)
Kajal - Chat-only UI with wallet, integrated into Jarvis
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from utils.logger import logger


class KajalScreen(Screen):
    """Kajal chat-only screen with wallet"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'kajal'
        self.jarvis_money = 0.0
        self.user_money = 0.0
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Kajal - Chat Only", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        self.history = Label(
            text="Kajal ready (chat only). Legal earning assistant.",
            size_hint_y=0.6,
            halign='left', valign='top'
        )
        self.history.bind(width=lambda *x: self.history.setter('text_size')(self.history, (None, None)))
        layout.add_widget(self.history)

        wallet_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(10))
        self.wallet_label = Label(
            text=f"Jarvis Money: ₹{self.jarvis_money} | User Money: ₹{self.user_money}",
            halign='left', valign='middle'
        )
        self.wallet_label.bind(width=lambda *x: self.wallet_label.setter('text_size')(self.wallet_label, (None, None)))
        wallet_layout.add_widget(self.wallet_label)

        wallet_btn = Button(text="Wallet", size_hint_x=0.3)
        wallet_btn.bind(on_press=self.show_wallet)
        wallet_layout.add_widget(wallet_btn)
        layout.add_widget(wallet_layout)

        self.input = TextInput(
            hint_text="Type...",
            multiline=False, size_hint_y=None, height=dp(40)
        )
        layout.add_widget(self.input)

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))

        send_btn = Button(text="Send")
        send_btn.bind(on_press=self.on_send)
        btn_layout.add_widget(send_btn)

        convert_btn = Button(text="Convert to INR")
        convert_btn.bind(on_press=self.convert_to_inr)
        btn_layout.add_widget(convert_btn)

        layout.add_widget(btn_layout)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def on_send(self, instance):
        try:
            msg = self.input.text.strip()
            if not msg:
                return
            self.history.text += f"\nYou: {msg}"
            self.history.text += f"\nKajal: (legal earning assistant placeholder)"
            self.input.text = ""
        except Exception as e:
            logger.error(f"Failed to send message: {e}", feature="ui_kajal")
            self.history.text += f"\nError: {e}"

    def show_wallet(self, instance):
        try:
            self.wallet_label.text = f"Jarvis Money: ₹{self.jarvis_money} | User Money: ₹{self.user_money}"
        except Exception as e:
            logger.error(f"Failed to show wallet: {e}", feature="ui_kajal")

    def convert_to_inr(self, instance):
        try:
            amount = 10.0
            currency = "USD"
            charge = 1.0
            converted = amount - charge
            self.jarvis_money += converted / 2
            self.user_money += converted / 2
            self.wallet_label.text = f"Kamaya: ${amount} | Charge: ₹{charge} | Mila: ₹{converted}"
            self.history.text += f"\nKajal: ${amount} convert kiya, charge ₹{charge}, mila ₹{converted}"
        except Exception as e:
            logger.error(f"Failed to convert: {e}", feature="ui_kajal")

    def go_back(self, instance):
        self.manager.current = 'main'
