"""
News & Emergency Alerts Screen (Feature 18)
News and government emergency alerts
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.metrics import dp
from services.news import news_alerts
from utils.logger import logger


class NewsScreen(Screen):
    """News and emergency alerts screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'news'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="News Aur Alerts", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        desc = Label(
            text="News aur sarkari emergency alerts. Offline mode me bhi available.",
            size_hint_y=None, height=dp(50)
        )
        layout.add_widget(desc)

        self.status_label = Label(text="", size_hint_y=None, height=dp(40))
        layout.add_widget(self.status_label)

        btn_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(160), spacing=dp(10))

        enable_btn = Button(text="News ON Karein")
        enable_btn.bind(on_press=self.enable_news)
        btn_layout.add_widget(enable_btn)

        alerts_btn = Button(text="Emergency Alerts Dikhayein")
        alerts_btn.bind(on_press=self.show_alerts)
        btn_layout.add_widget(alerts_btn)

        sources_btn = Button(text="News Sources")
        sources_btn.bind(on_press=self.show_sources)
        btn_layout.add_widget(sources_btn)

        disable_btn = Button(text="News OFF Karein")
        disable_btn.bind(on_press=self.disable_news)
        btn_layout.add_widget(disable_btn)

        layout.add_widget(btn_layout)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def enable_news(self, instance):
        try:
            news_alerts.enable_news()
            self.status_label.text = "News ON ho gaya."
        except Exception as e:
            logger.error(f"Failed to enable news: {e}", feature="ui_news")
            self.status_label.text = "Error aaya hai."

    def disable_news(self, instance):
        try:
            news_alerts.disable_news()
            self.status_label.text = "News OFF ho gaya."
        except Exception as e:
            logger.error(f"Failed to disable news: {e}", feature="ui_news")
            self.status_label.text = "Error aaya hai."

    def show_alerts(self, instance):
        try:
            alerts = news_alerts.get_emergency_alerts()
            if alerts:
                self.status_label.text = f"Emergency Alerts: {len(alerts)} active"
            else:
                self.status_label.text = "Koi emergency alert nahi hai."
        except Exception as e:
            logger.error(f"Failed to get alerts: {e}", feature="ui_news")
            self.status_label.text = "Error aaya hai."

    def show_sources(self, instance):
        try:
            sources = news_alerts.news_sources
            self.status_label.text = "Sources: " + ", ".join(sources[:3])
        except Exception as e:
            logger.error(f"Failed to get sources: {e}", feature="ui_news")
            self.status_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
