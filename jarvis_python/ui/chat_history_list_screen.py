"""
Chat History List Screen
Full chat history viewer like a real chatbot - session list, search, view conversations.
Closes when user switches away from chat window.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.gridlayout import GridLayout
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.properties import StringProperty, ListProperty

from services.chat_history import chat_history_manager
from utils.logger import logger


class ChatHistoryListScreen(Screen):
    """Full Chat History List - like real AI chatbot"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'chat_history_list'
        self.selected_session_id = None
        self._build_ui()

    def _build_ui(self):
        """Build the chat history list screen UI"""
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        # Header
        header_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))
        title = Label(text="Chat History", font_size='24sp', size_hint_x=0.7, halign='left', valign='middle')
        title.bind(width=lambda *x: title.setter('text_size')(title, (title.width, None)))
        header_layout.add_widget(title)

        close_btn = Button(text="Close", size_hint_x=0.15)
        close_btn.bind(on_press=self.go_back)
        header_layout.add_widget(close_btn)

        new_chat_btn = Button(text="New Chat", size_hint_x=0.15)
        new_chat_btn.bind(on_press=self.new_chat)
        header_layout.add_widget(new_chat_btn)
        layout.add_widget(header_layout)

        # Search bar
        search_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))
        self.search_input = TextInput(
            hint_text="Search messages...",
            multiline=False,
            size_hint_x=0.7
        )
        self.search_input.bind(text=self.on_search_text)
        search_layout.add_widget(self.search_input)

        search_btn = Button(text="Search", size_hint_x=0.15)
        search_btn.bind(on_press=self.perform_search)
        search_layout.add_widget(search_btn)

        clear_search_btn = Button(text="Clear", size_hint_x=0.15)
        clear_search_btn.bind(on_press=self.clear_search)
        search_layout.add_widget(clear_search_btn)
        layout.add_widget(search_layout)

        # Session list / Messages view (split view on tablet, stacked on phone)
        self.content_container = BoxLayout(orientation='vertical', size_hint=(1, 1))
        layout.add_widget(self.content_container)

        self.add_widget(layout)

        # Load initial sessions
        Clock.schedule_once(lambda dt: self.load_sessions(), 0.5)

    def load_sessions(self):
        """Load and display all chat sessions"""
        try:
            self.content_container.clear_widgets()

            sessions = chat_history_manager.get_all_sessions()

            if not sessions:
                empty_label = Label(
                    text="No chat history yet.\nStart a conversation to see history here.",
                    halign='center',
                    valign='middle',
                    color=(0.6, 0.6, 0.6, 1)
                )
                self.content_container.add_widget(empty_label)
                return

            # Sessions list
            sessions_label = Label(
                text=f"[b]Sessions ({len(sessions)})[/b]",
                font_size='16sp',
                size_hint_y=None,
                height=dp(40),
                markup=True,
                halign='left'
            )
            sessions_label.bind(width=lambda *x: sessions_label.setter('text_size')(sessions_label, (sessions_label.width, None)))
            self.content_container.add_widget(sessions_label)

            # Scrollable session list
            scroll = ScrollView(size_hint=(1, 1))
            sessions_grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(5))
            sessions_grid.bind(minimum_height=sessions_grid.setter('height'))

            for session in reversed(sessions):  # Most recent first
                session_btn = self._create_session_button(session)
                sessions_grid.add_widget(session_btn)

            scroll.add_widget(sessions_grid)
            self.content_container.add_widget(scroll)

        except Exception as e:
            logger.error(f"Failed to load sessions: {e}", feature="ui_chat_history_list")
            error_label = Label(text=f"Error: {e}", color=(1, 0, 0, 1))
            self.content_container.add_widget(error_label)

    def _create_session_button(self, session: dict) -> Button:
        """Create a button for a session"""
        session_id = session.get('session_id', '')
        name = session.get('name', 'Unnamed')
        started = session.get('started_at', '')[:16]
        msg_count = session.get('message_count', 0)
        is_active = session.get('is_active', False)

        # Format display text
        active_marker = " ●" if is_active else ""
        display_text = f"{name}{active_marker}\n{started} • {msg_count} messages"

        btn = Button(
            text=display_text,
            size_hint_y=None,
            height=dp(70),
            halign='left',
            valign='middle',
            text_size=(Window.width - 40, None),
            background_color=(0.2, 0.2, 0.3, 1) if is_active else (0.15, 0.15, 0.2, 1)
        )
        btn.bind(width=lambda *x: btn.setter('text_size')(btn, (btn.width, None)))
        btn.bind(on_press=lambda b, sid=session_id: self.view_session(sid))

        # Long press for delete
        btn.bind(on_long_press=lambda b, sid=session_id: self.confirm_delete_session(sid))

        return btn

    def view_session(self, session_id: str):
        """View messages for a specific session"""
        try:
            self.selected_session_id = session_id
            messages = chat_history_manager.get_session_messages(session_id)
            session = None
            for s in chat_history_manager.get_all_sessions():
                if s.get('session_id') == session_id:
                    session = s
                    break

            self.content_container.clear_widgets()

            # Back button
            back_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
            back_btn = Button(text="← Back to Sessions", size_hint_x=0.5)
            back_btn.bind(on_press=lambda x: self.load_sessions())
            back_layout.add_widget(back_btn)

            if session:
                session_name = session.get('name', 'Unknown')
                title = Label(text=f"[b]{session_name}[/b]", font_size='18sp', size_hint_x=0.5, markup=True, halign='right')
                title.bind(width=lambda *x: title.setter('text_size')(title, (title.width, None)))
                back_layout.add_widget(title)

            self.content_container.add_widget(back_layout)

            # Messages list
            if not messages:
                empty = Label(text="No messages in this session", halign='center', color=(0.6, 0.6, 0.6, 1))
                self.content_container.add_widget(empty)
                return

            scroll = ScrollView(size_hint=(1, 1))
            messages_grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(5))
            messages_grid.bind(minimum_height=messages_grid.setter('height'))

            for msg in messages:
                msg_widget = self._create_message_widget(msg)
                messages_grid.add_widget(msg_widget)

            scroll.add_widget(messages_grid)
            self.content_container.add_widget(scroll)

            # Session actions
            actions_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))

            delete_btn = Button(text="Delete Session")
            delete_btn.bind(on_press=lambda x: self.confirm_delete_session(session_id))
            actions_layout.add_widget(delete_btn)

            export_btn = Button(text="Export")
            export_btn.bind(on_press=lambda x: self.export_session(session_id))
            actions_layout.add_widget(export_btn)

            self.content_container.add_widget(actions_layout)

        except Exception as e:
            logger.error(f"Failed to view session: {e}", feature="ui_chat_history_list")
            self._show_popup("Error", f"Failed to view session: {e}")

    def _create_message_widget(self, msg: dict) -> BoxLayout:
        """Create a message bubble widget"""
        sender = msg.get('sender', 'unknown')
        message = msg.get('message', '')
        timestamp = msg.get('timestamp', '')[:16]

        is_user = sender == 'user'

        container = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(80), padding=dp(5))

        if is_user:
            # User messages on right
            spacer = Label(size_hint_x=0.2)
            container.add_widget(spacer)

        # Message bubble
        bubble = BoxLayout(orientation='vertical', size_hint_x=0.8 if is_user else 0.8, padding=dp(10))
        bubble.bind(minimum_height=bubble.setter('height'))

        # Sender label
        sender_text = "You" if is_user else "Jarvis"
        sender_label = Label(
            text=sender_text,
            font_size='12sp',
            size_hint_y=None,
            height=dp(20),
            color=(0.8, 0.8, 0.8, 1),
            halign='right' if is_user else 'left'
        )
        bubble.add_widget(sender_label)

        # Message text
        msg_label = Label(
            text=message,
            font_size='14sp',
            size_hint_y=None,
            halign='right' if is_user else 'left',
            valign='top',
            text_size=(Window.width * 0.65, None),
            color=(1, 1, 1, 1) if is_user else (0.9, 0.9, 0.9, 1)
        )
        msg_label.bind(texture_size=msg_label.setter('size'))
        bubble.add_widget(msg_label)

        # Timestamp
        time_label = Label(
            text=timestamp,
            font_size='10sp',
            size_hint_y=None,
            height=dp(15),
            color=(0.5, 0.5, 0.5, 1),
            halign='right' if is_user else 'left'
        )
        bubble.add_widget(time_label)

        container.add_widget(bubble)

        if not is_user:
            spacer = Label(size_hint_x=0.2)
            container.add_widget(spacer)

        # Set container height based on bubble
        container.height = max(dp(80), bubble.height + dp(10))

        return container

    def confirm_delete_session(self, session_id: str):
        """Confirm session deletion"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text="Delete this chat session?", size_hint_y=None, height=dp(40)))

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(10))
        yes_btn = Button(text="Yes, Delete")
        no_btn = Button(text="Cancel")
        btn_layout.add_widget(yes_btn)
        btn_layout.add_widget(no_btn)
        content.add_widget(btn_layout)

        popup = Popup(title="Confirm Delete", content=content, size_hint=(0.8, 0.3))

        def on_yes(btn):
            if chat_history_manager.delete_session(session_id):
                self._show_popup("Deleted", "Session deleted")
                self.load_sessions()
            else:
                self._show_popup("Error", "Failed to delete session")
            popup.dismiss()

        yes_btn.bind(on_press=on_yes)
        no_btn.bind(on_press=popup.dismiss)

        popup.open()

    def export_session(self, session_id: str):
        """Export session to clipboard"""
        try:
            text = chat_history_manager.export_chat_history(session_id, format="text")
            from core.android_bridge import clipboard_copy
            if clipboard_copy(text):
                self._show_popup("Exported", "Copied to clipboard!")
            else:
                self._show_popup("Exported", "Text exported (clipboard not available on desktop)")
        except Exception as e:
            logger.error(f"Failed to export session: {e}", feature="ui_chat_history_list")
            self._show_popup("Error", f"Export failed: {e}")

    def new_chat(self, instance):
        """Start a new chat session"""
        chat_history_manager.start_new_session()
        self.load_sessions()
        self._show_popup("New Chat", "New chat session started")

    def on_search_text(self, instance, value):
        """Handle search text change"""
        pass

    def perform_search(self, instance):
        """Perform search across all messages"""
        query = self.search_input.text.strip()
        if not query:
            self.load_sessions()
            return

        try:
            results = chat_history_manager.search_messages(query)

            self.content_container.clear_widgets()

            result_label = Label(
                text=f"[b]Search Results for '{query}' ({len(results)} matches)[/b]",
                font_size='16sp',
                size_hint_y=None,
                height=dp(40),
                markup=True,
                halign='left'
            )
            result_label.bind(width=lambda *x: result_label.setter('text_size')(result_label, (result_label.width, None)))
            self.content_container.add_widget(result_label)

            if not results:
                no_results = Label(text="No messages found", halign='center', color=(0.6, 0.6, 0.6, 1))
                self.content_container.add_widget(no_results)
                return

            scroll = ScrollView(size_hint=(1, 1))
            results_grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(5))
            results_grid.bind(minimum_height=results_grid.setter('height'))

            for msg in results:
                session_id = msg.get('session_id', '')
                timestamp = msg.get('timestamp', '')[:16]
                message = msg.get('message', '')[:100]
                sender = "You" if msg.get('sender') == 'user' else "Jarvis"

                btn = Button(
                    text=f"[{timestamp}] {sender}: {message}",
                    size_hint_y=None,
                    height=dp(60),
                    halign='left',
                    valign='middle'
                )
                btn.bind(width=lambda *x: btn.setter('text_size')(btn, (btn.width, None)))
                btn.bind(on_press=lambda b, sid=session_id: self.view_session(sid))
                results_grid.add_widget(btn)

            scroll.add_widget(results_grid)
            self.content_container.add_widget(scroll)

        except Exception as e:
            logger.error(f"Search failed: {e}", feature="ui_chat_history_list")
            self._show_popup("Error", f"Search failed: {e}")

    def clear_search(self, instance):
        """Clear search and reload sessions"""
        self.search_input.text = ""
        self.load_sessions()

    def _show_popup(self, title: str, message: str):
        """Show a simple popup"""
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.8, 0.3))
        popup.open()

    def go_back(self, instance):
        """Go back to chat screen"""
        self.manager.current = 'main'

    def on_leave(self):
        """Called when leaving screen"""
        pass


class ChatHistoryPopup(Popup):
    """Quick history popup"""
    pass