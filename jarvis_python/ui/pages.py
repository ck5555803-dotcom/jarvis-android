from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button

class DoctorPage(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.add_widget(Label(text="Jarvis Doctor", font_size=20))
        self.status = Label(text="Status: OK")
        self.add_widget(self.status)
        self.add_widget(Button(text="Auto Fix"))
        self.add_widget(Button(text="Health Report"))

class KajalPage(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.add_widget(Label(text="Kajal (Chat Only)", font_size=20))
        self.add_widget(Label(text="Wallet: 0"))

class DataLimitPage(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.add_widget(Label(text="Data Limit", font_size=20))
        self.add_widget(Label(text="Jarvis: 0MB / 1GB"))