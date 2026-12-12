"""
Kivy Doctor Screen
Jarvis Doctor - self-healing health report screen
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.properties import StringProperty

from services.self_healing import self_healing
from utils.logger import logger


class DoctorKivyScreen(Screen):
    """Jarvis Doctor - Self-healing screen"""

    health_text = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'doctor'
        self._build_ui()

    def _build_ui(self):
        """Build the doctor screen UI"""
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Jarvis Doctor", font_size='24sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        self.status_label = Label(text="Checking health...", size_hint_y=None, height=dp(40))
        layout.add_widget(self.status_label)

        self.feature_scroll = ScrollView(size_hint=(1, 1))
        self.feature_label = Label(
            text="Loading features...",
            size_hint_y=None,
            height=dp(300),
            text_size=(Window.width - 20, None),
            halign='left',
            valign='top'
        )
        self.feature_label.bind(width=lambda *x: self.feature_label.setter('text_size')(self.feature_label, (Window.width - 20, None)))
        self.feature_scroll.add_widget(self.feature_label)
        layout.add_widget(self.feature_scroll)

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))

        auto_fix_btn = Button(text="Auto Fix")
        auto_fix_btn.bind(on_press=self.auto_fix)
        btn_layout.add_widget(auto_fix_btn)

        health_report_btn = Button(text="Health Report")
        health_report_btn.bind(on_press=self.show_health_report)
        btn_layout.add_widget(health_report_btn)

        back_btn = Button(text="Back")
        back_btn.bind(on_press=self.go_back)
        btn_layout.add_widget(back_btn)

        layout.add_widget(btn_layout)
        self.add_widget(layout)

        Clock.schedule_once(lambda dt: self.refresh_health(), 0.5)

    def refresh_health(self):
        """Refresh health report"""
        try:
            report = self_healing.generate_health_report()

            self.status_label.text = f"Status: {'Healthy' if report['failed_count'] == 0 else 'Needs Attention'}"

            feature_text = f"Working: {report['working_count']} | Failed: {report['failed_count']} | Skipped: {report['skipped_count']}\n\n"

            for feat in report['categories']['working'][:10]:
                feature_text += f"✅ {feat['feature']}\n"

            for feat in report['categories']['failed'][:10]:
                feature_text += f"❌ {feat['feature']} - {feat.get('error', 'Unknown error')}\n"

            for feat in report['categories']['skipped'][:10]:
                feature_text += f"⚠️ {feat['feature']} - Skipped (3-fail rule)\n"

            self.feature_label.text = feature_text

        except Exception as e:
            logger.error(f"Failed to refresh health: {e}", feature="ui_doctor_kivy")
            self.status_label.text = "Error loading health"

    def auto_fix(self, instance):
        """Run auto-fix"""
        try:
            fix = self_healing.auto_fix()
            popup_content = Label(text=f"{fix['summary']}\nApplied: {len(fix['applied'])} | Failed: {len(fix['failed'])}")
            popup = Popup(title="Auto Fix Result", content=popup_content, size_hint=(0.8, 0.4))
            popup.open()
            self.refresh_health()
        except Exception as e:
            logger.error(f"Failed to auto-fix: {e}", feature="ui_doctor_kivy")

    def show_health_report(self, instance):
        """Show detailed health report"""
        try:
            report = self_healing.generate_health_report()
            text = f"""Health Report
Generated: {report['generated_at']}

Working: {report['working_count']}
Failed: {report['failed_count']}
Skipped: {report['skipped_count']}
Total: {report['total_features']}

Retry Summary:
"""
            for feature, count in report.get('retry_summary', {}).items():
                text += f"  {feature}: {count} attempts\n"

            popup_content = Label(text=text, text_size=(Window.width - 40, None), halign='left', valign='top')
            popup_content.bind(width=lambda *x: popup_content.setter('text_size')(popup_content, (Window.width - 40, None)))
            popup = Popup(title="Health Report", content=popup_content, size_hint=(0.9, 0.8))
            popup.open()
        except Exception as e:
            logger.error(f"Failed to show health report: {e}", feature="ui_doctor_kivy")

    def go_back(self, instance):
        """Go back to main screen"""
        self.manager.current = 'main'
