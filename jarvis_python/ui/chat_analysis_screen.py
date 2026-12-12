"""
Chat Analysis Screen
Shows analysis of current session chat history with insights, topics, sentiment.
Auto-closes when user switches away from chat window.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.properties import StringProperty

from services.chat_history import chat_history_manager
from utils.logger import logger


class ChatAnalysisScreen(Screen):
    """Chat History Analysis Screen for current session"""

    analysis_text = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'chat_analysis'
        self._build_ui()

    def _build_ui(self):
        """Build the chat analysis screen UI"""
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        # Header
        header_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))
        title = Label(text="Chat Analysis", font_size='24sp', size_hint_x=0.8, halign='left', valign='middle')
        title.bind(width=lambda *x: title.setter('text_size')(title, (title.width, None)))
        header_layout.add_widget(title)

        close_btn = Button(text="Close", size_hint_x=0.2)
        close_btn.bind(on_press=self.go_back)
        header_layout.add_widget(close_btn)
        layout.add_widget(header_layout)

        # Session info
        self.session_info_label = Label(
            text="Loading...",
            size_hint_y=None,
            height=dp(60),
            text_size=(Window.width - 20, None),
            halign='left',
            valign='top',
            color=(0.8, 0.8, 0.8, 1)
        )
        self.session_info_label.bind(width=lambda *x: self.session_info_label.setter('text_size')(self.session_info_label, (Window.width - 20, None)))
        layout.add_widget(self.session_info_label)

        # Analysis content
        self.analysis_scroll = ScrollView(size_hint=(1, 1))
        self.analysis_label = Label(
            text="Analyzing chat history...",
            size_hint_y=None,
            height=dp(400),
            text_size=(Window.width - 20, None),
            halign='left',
            valign='top'
        )
        self.analysis_label.bind(width=lambda *x: self.analysis_label.setter('text_size')(self.analysis_label, (Window.width - 20, None)))
        self.analysis_scroll.add_widget(self.analysis_label)
        layout.add_widget(self.analysis_scroll)

        # Buttons
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))

        refresh_btn = Button(text="Refresh Analysis")
        refresh_btn.bind(on_press=self.refresh_analysis)
        btn_layout.add_widget(refresh_btn)

        export_btn = Button(text="Export (Text)")
        export_btn.bind(on_press=self.export_text)
        btn_layout.add_widget(export_btn)

        export_json_btn = Button(text="Export (JSON)")
        export_json_btn.bind(on_press=self.export_json)
        btn_layout.add_widget(export_json_btn)

        learnings_btn = Button(text="View Learnings")
        learnings_btn.bind(on_press=self.show_learnings)
        btn_layout.add_widget(learnings_btn)

        layout.add_widget(btn_layout)
        self.add_widget(layout)

        # Schedule initial load
        Clock.schedule_once(lambda dt: self.refresh_analysis(), 0.5)

    def on_enter(self):
        """Called when screen is entered"""
        self.refresh_analysis()

    def on_leave(self):
        """Called when screen is left - auto-close behavior"""
        pass

    def refresh_analysis(self, instance=None):
        """Refresh the analysis display"""
        try:
            # Get current session
            active_session = chat_history_manager.get_active_session()
            if not active_session:
                self.session_info_label.text = "No active session"
                self.analysis_label.text = "Start a chat to see analysis"
                return

            session_id = active_session.get('session_id')
            self.session_info_label.text = (
                f"Session: {active_session.get('name', 'Unknown')}\n"
                f"Started: {active_session.get('started_at', '')[:16]}\n"
                f"Messages: {active_session.get('message_count', 0)}"
            )

            # Analyze current session
            analysis = chat_history_manager.analyze_chat_history(session_id)

            # Build analysis text
            text = f"[b]Session Analysis[/b]\n\n"
            text += f"Total Messages: {analysis['total_messages']}\n"
            text += f"Your Messages: {analysis['user_messages']}\n"
            text += f"Jarvis Responses: {analysis['jarvis_messages']}\n"
            text += f"Sentiment: [b]{analysis['sentiment'].capitalize()}[/b]\n\n"

            text += f"[b]Summary:[/b]\n{analysis['analysis']}\n\n"

            if analysis['common_topics']:
                text += f"[b]Common Topics:[/b]\n"
                for topic, count in analysis['common_topics'][:10]:
                    text += f"  • {topic} ({count} times)\n"
            else:
                text += "No common topics found yet.\n"

            self.analysis_label.text = text

        except Exception as e:
            logger.error(f"Failed to refresh analysis: {e}", feature="ui_chat_analysis")
            self.analysis_label.text = f"Error loading analysis: {e}"

    def export_text(self, instance):
        """Export chat history as text"""
        try:
            active_session = chat_history_manager.get_active_session()
            if not active_session:
                self._show_popup("Error", "No active session")
                return

            session_id = active_session.get('session_id')
            text = chat_history_manager.export_chat_history(session_id, format="text")

            # Copy to clipboard
            from core.android_bridge import clipboard_copy
            if clipboard_copy(text):
                self._show_popup("Exported", "Chat history copied to clipboard!")
            else:
                self._show_popup("Exported", "Text exported (clipboard not available on desktop)")

            # Also show in popup for desktop
            popup_content = TextInput(text=text, readonly=True, multiline=True)
            popup = Popup(title="Chat History Export (Text)", content=popup_content, size_hint=(0.9, 0.8))
            popup.open()

        except Exception as e:
            logger.error(f"Failed to export text: {e}", feature="ui_chat_analysis")
            self._show_popup("Error", f"Export failed: {e}")

    def export_json(self, instance):
        """Export chat history as JSON"""
        try:
            active_session = chat_history_manager.get_active_session()
            if not active_session:
                self._show_popup("Error", "No active session")
                return

            session_id = active_session.get('session_id')
            json_text = chat_history_manager.export_chat_history(session_id, format="json")

            from core.android_bridge import clipboard_copy
            if clipboard_copy(json_text):
                self._show_popup("Exported", "JSON copied to clipboard!")
            else:
                self._show_popup("Exported", "JSON exported (clipboard not available on desktop)")

            popup_content = TextInput(text=json_text, readonly=True, multiline=True)
            popup = Popup(title="Chat History Export (JSON)", content=popup_content, size_hint=(0.9, 0.8))
            popup.open()

        except Exception as e:
            logger.error(f"Failed to export JSON: {e}", feature="ui_chat_analysis")
            self._show_popup("Error", f"Export failed: {e}")

    def show_learnings(self, instance):
        """Show learnings from chat history"""
        try:
            learnings = chat_history_manager.get_learning_from_history()

            if not learnings:
                text = "No learnings extracted yet.\nChat more to generate learnings!"
            else:
                text = "[b]Learnings from Chat History:[/b]\n\n"
                for i, learning in enumerate(learnings, 1):
                    text += f"{i}. {learning}\n\n"

            popup_content = Label(text=text, text_size=(Window.width - 40, None), halign='left', valign='top')
            popup_content.bind(width=lambda *x: popup_content.setter('text_size')(popup_content, (Window.width - 40, None)))
            popup = Popup(title="Learnings", content=popup_content, size_hint=(0.9, 0.7))
            popup.open()

        except Exception as e:
            logger.error(f"Failed to show learnings: {e}", feature="ui_chat_analysis")
            self._show_popup("Error", f"Failed: {e}")

    def _show_popup(self, title: str, message: str):
        """Show a simple popup"""
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.8, 0.3))
        popup.open()

    def go_back(self, instance):
        """Go back to chat screen"""
        self.manager.current = 'main'


class ChatAnalysisPopup(Popup):
    """Popup for quick analysis view"""
    pass