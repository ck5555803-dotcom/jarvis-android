"""
Debug Page Screen
Displays crashes, ANRs, logcat, and system status
Part of feature: Self-Healing Hardening (Feature 45)
Shows: crash count, ANR count, recent errors, health report, 3-fail rule status
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from services.self_healing import self_healing
from services.error_handler import handle_error, logger
from utils.file_manager import file_manager
from datetime import datetime


class DebugScreen(Screen):
    """Debug page for crash analysis and system health"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'debug'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        # Header
        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))
        title = Label(text="Debug Page", font_size='20sp', bold=True)
        header.add_widget(title)

        close_btn = Button(text="Close", size_hint_x=0.2)
        close_btn.bind(on_press=self.go_back)
        header.add_widget(close_btn)
        layout.add_widget(header)

        # Status section
        status_label = Label(text="System Health", font_size='16sp', bold=True)
        layout.add_widget(status_label)

        # Health info
        self.health_info = Label(text="Loading...", size_hint_y=None, height=dp(80), text_size=(Window.width - 40, None))
        layout.add_widget(self.health_info)

        # Crash/ANR stats
        stats_label = Label(text="Error Statistics", font_size='16sp', bold=True)
        layout.add_widget(stats_label)

        self.stats_info = Label(text="Loading error stats...", size_hint_y=None, height=dp(60), text_size=(Window.width - 40, None))
        layout.add_widget(self.stats_info)

        # 3-Fail Rule status
        skip_label = Label(text="Skipped Features (3-fail rule)", font_size='16sp', bold=True)
        layout.add_widget(skip_label)

        self.skipped_info = Label(text="Loading skipped features...", size_hint_y=None, height=dp(60), text_size=(Window.width - 40, None))
        layout.add_widget(self.skipped_info)

        # Buttons row
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))

        health_btn = Button(text="Generate Health Report", size_hint_x=0.5)
        health_btn.bind(on_press=self.generate_report)
        btn_layout.add_widget(health_btn)

        clear_btn = Button(text="Clear Health Data", size_hint_x=0.5)
        clear_btn.bind(on_press=self.clear_data)
        btn_layout.add_widget(clear_btn)
        layout.add_widget(btn_layout)

        # Log output area
        log_label = Label(text="Recent Errors:", font_size='14sp', bold=True)
        layout.add_widget(log_label)

        self.log_scroll = ScrollView(size_hint_y=1)
        self.log_text = Label(text="", size_hint_y=None, text_size=(Window.width - 40, None), font_name='monospace')
        self.log_text.bind(width=lambda *x: self.log_text.setter('text_size')(self.log_text, (self.log_text.width, None)))
        self.log_scroll.add_widget(self.log_text)
        layout.add_widget(self.log_scroll)

        self.add_widget(layout)
        self.load_debug_info()

    def load_debug_info(self):
        """Load debug and health information"""
        try:
            # Health report
            report = self_healing.generate_health_report()
            
            working = report.get('working_count', 0)
            failed = report.get('failed_count', 0)
            skipped = report.get('skipped_count', 0)
            total = report.get('total_features', 0)
            
            self.health_info.text = (
                f"Status: {'Healthy' if failed == 0 else 'Unhealthy'}\n"
                f"Working: {working} | Failed: {failed} | Skipped: {skipped} | Total: {total}"
            )

            # Error statistics
            stats = (
                f"Failed features: {failed}\n"
                f"Skipped features (3-fail): {skipped}\n"
                f"Total features: {total}\n"
                f"Generated: {report.get('generated_at', 'N/A')}"
            )
            self.stats_info.text = stats

            # Skipped features details
            failed_features = self_healing.load_failed_features()
            skipped_list = [f['feature'] + ": " + f.get('permanent_reason', '3-fail rule') 
                          for f in failed_features if f['status'] == 'skipped']
            
            if skipped_list:
                self.skipped_info.text = "; ".join(skipped_list[:10])  # Show first 10
            else:
                self.skipped_info.text = "No skipped features"

            # Log text - show recent failures
            log_lines = []
            for f in failed_features[-20:]:  # Last 20 failures
                try:
                    time_str = f.get('last_attempt', f.get('first_attempt', 'unknown'))
                    log_lines.append(f"{f['feature']}: {f.get('error', 'unknown error')[:60]} (attempt {f.get('attempts', '?')}) at {time_str}")
                except:
                    pass
            
            if log_lines:
                self.log_text.text = "\n".join(log_lines)
            else:
                self.log_text.text = "No recorded errors"

        except Exception as e:
            logger.error(f"Failed to load debug info: {e}", feature="debug_screen")
            self.health_info.text = "Error loading debug info"
            self.stats_info.text = "Error loading stats"
            self.skipped_info.text = "Error loading skipped"
            self.log_text.text = "Error loading logs"

    def generate_report(self, instance):
        """Generate and display detailed health report"""
        report = self_healing.generate_health_report()
        # Simple popup with key stats
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text=f"Health Report Generated: {report.get('generated_at', 'N/A')}"))
        content.add_widget(Label(text=f"Total Features: {report.get('total_features', 0)}"))
        content.add_widget(Label(text=f"Working: {report.get('working_count', 0)}"))
        content.add_widget(Label(text=f"Failed: {report.get('failed_count', 0)}"))
        content.add_widget(Label(text=f"Skipped: {report.get('skipped_count', 0)}"))
        
        if report.get('categories', {}).get('failed'):
            content.add_widget(Label(text="Failed Features:"))
            for f in report['categories']['failed'][:5]:
                content.add_widget(Label(text=f"- {f['feature']}: {f.get('error', '')[:50]}"))

        popup = Popup(title="Health Report", content=content, size_hint=(0.9, 0.8))
        popup.open()

    def clear_data(self, instance):
        """Clear all health/data files"""
        try:
            self_healing.clear_health_data()
            self.load_debug_info()
            self._show_popup("Cleared", "All health data cleared successfully")
        except Exception as e:
            self._show_popup("Error", f"Failed to clear data: {e}")

    def _show_popup(self, title: str, message: str):
        """Show a simple popup"""
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.6, 0.3))
        popup.open()

    def go_back(self, instance):
        self.manager.current = 'main'