"""
Kivy Chat Screen
Main chat interface screen for Jarvis Android UI
Features: voice mode toggle, chat history analysis, history list, copy/paste
"""

from datetime import datetime

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.properties import StringProperty

from core.jarvis import jarvis
from core.text_to_speech import tts
from core.speech_recognition import speech_recognition
from core.wake_word_detector import wake_word_detector
from services.background_service import background_service
from services.chat_history import chat_history_manager
from config.data_limits import data_limit_manager
from utils.logger import logger
from core.android_bridge import clipboard_copy, clipboard_paste


class ChatScreen(Screen):
    """Main chat interface screen"""

    chat_text = StringProperty("")
    data_usage_text = StringProperty("")
    status_text = StringProperty("Jarvis Ready")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'main'
        self.messages = []  # Store message objects for copy/paste
        self._build_ui()

    def _build_ui(self):
        """Build the main screen UI"""
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        # Data meter
        self.data_meter = ProgressBar(max=1000, value=0, height=dp(20))
        layout.add_widget(self.data_meter)

        self.data_label = Label(text="Data: 0MB / 1024MB", size_hint_y=None, height=dp(30))
        layout.add_widget(self.data_label)

        # Chat display with scroll
        self.chat_scroll = ScrollView(size_hint=(1, 1))
        self.chat_label = Label(
            text="Sir, main aapka AI assistant Jarvis hoon. Aap mujhe 'Jarvis' bolke wake up kar sakte ho.",
            size_hint_y=None,
            height=dp(400),
            text_size=(Window.width - 20, None),
            halign='left',
            valign='top'
        )
        self.chat_label.bind(width=lambda *x: self.chat_label.setter('text_size')(self.chat_label, (Window.width - 20, None)))
        self.chat_scroll.add_widget(self.chat_label)
        layout.add_widget(self.chat_scroll)

        # Input area
        input_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))
        self.text_input = TextInput(hint_text="Type your message...", multiline=False)
        input_layout.add_widget(self.text_input)

        send_btn = Button(text="Send", size_hint_x=None, width=dp(80))
        send_btn.bind(on_press=self.send_message)
        input_layout.add_widget(send_btn)

        # Voice mode toggle button (feature 55)
        self.voice_btn = Button(text="🎤 Voice OFF", size_hint_x=None, width=dp(100))
        self.voice_btn.bind(on_press=self.toggle_voice)
        input_layout.add_widget(self.voice_btn)

        layout.add_widget(input_layout)

        # Action buttons row 1
        action_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(5))

        doctor_btn = Button(text="Doctor", size_hint_x=None, width=dp(70))
        doctor_btn.bind(on_press=self.go_to_doctor)
        action_layout.add_widget(doctor_btn)

        settings_btn = Button(text="Settings", size_hint_x=None, width=dp(70))
        settings_btn.bind(on_press=self.go_to_settings)
        action_layout.add_widget(settings_btn)

        minimize_btn = Button(text="Minimize", size_hint_x=None, width=dp(70))
        minimize_btn.bind(on_press=self.minimize)
        action_layout.add_widget(minimize_btn)

        layout.add_widget(action_layout)

        # Action buttons row 2 - features
        action_layout2 = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(5))

        feature_btn = Button(text="Add Feature", size_hint_x=None, width=dp(90))
        feature_btn.bind(on_press=self.go_to_feature_request)
        action_layout2.add_widget(feature_btn)

        backup_btn = Button(text="Backup", size_hint_x=None, width=dp(70))
        backup_btn.bind(on_press=self.go_to_backup)
        action_layout2.add_widget(backup_btn)

        translator_btn = Button(text="Translator", size_hint_x=None, width=dp(80))
        translator_btn.bind(on_press=self.go_to_translator)
        action_layout2.add_widget(translator_btn)

        music_btn = Button(text="Music", size_hint_x=None, width=dp(60))
        music_btn.bind(on_press=self.go_to_music)
        action_layout2.add_widget(music_btn)

        news_btn = Button(text="News", size_hint_x=None, width=dp(60))
        news_btn.bind(on_press=self.go_to_news)
        action_layout2.add_widget(news_btn)

        maps_btn = Button(text="Maps", size_hint_x=None, width=dp(60))
        maps_btn.bind(on_press=self.go_to_maps)
        action_layout2.add_widget(maps_btn)

        # Offline Maps button (new feature)
        offline_maps_btn = Button(text="🗺️ Offline Maps", size_hint_x=None, width=dp(100))
        offline_maps_btn.bind(on_press=self.go_to_offline_maps)
        action_layout2.add_widget(offline_maps_btn)

        layout.add_widget(action_layout2)

        # Action buttons row 3 - more screens + CHAT HISTORY BUTTONS (feature 24)
        action_layout3 = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(5))

        bt_btn = Button(text="BT Chat", size_hint_x=None, width=dp(70))
        bt_btn.bind(on_press=self.go_to_bluetooth_chat)
        action_layout3.add_widget(bt_btn)

        kajal_btn = Button(text="Kajal", size_hint_x=None, width=dp(60))
        kajal_btn.bind(on_press=self.go_to_kajal)
        action_layout3.add_widget(kajal_btn)

        emergency_btn = Button(text="Emergency", size_hint_x=None, width=dp(80))
        emergency_btn.bind(on_press=self.go_to_emergency)
        action_layout3.add_widget(emergency_btn)

        survival_btn = Button(text="Survival", size_hint_x=None, width=dp(75))
        survival_btn.bind(on_press=self.go_to_survival)
        action_layout3.add_widget(survival_btn)

        # Chat History Analysis button (feature 24)
        analysis_btn = Button(text="📊 Analysis", size_hint_x=None, width=dp(80))
        analysis_btn.bind(on_press=self.go_to_chat_analysis)
        action_layout3.add_widget(analysis_btn)

        layout.add_widget(action_layout3)

        # Action buttons row 4 - Chat History List button (feature 24)
        action_layout4 = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(5))

        history_list_btn = Button(text="📜 History List", size_hint_x=None, width=dp(100))
        history_list_btn.bind(on_press=self.go_to_chat_history_list)
        action_layout4.add_widget(history_list_btn)

        clear_chat_btn = Button(text="Clear Chat", size_hint_x=None, width=dp(80))
        clear_chat_btn.bind(on_press=self.clear_chat)
        action_layout4.add_widget(clear_chat_btn)

        layout.add_widget(action_layout4)

        self.add_widget(layout)

        # Start data meter update
        Clock.schedule_interval(self.update_data_meter, 5)

        # Start new chat session
        chat_history_manager.start_new_session()

    def send_message(self, instance):
        """Send message from text input"""
        message = self.text_input.text.strip()
        if message:
            self.add_message(message, "user")
            self.text_input.text = ""
            response = jarvis.process_command(message)
            self.add_message(response, "jarvis")
            tts.speak(response)

    def add_message(self, message: str, sender: str):
        """Add message to chat display and history"""
        timestamp = datetime.now().strftime('%H:%M')
        prefix = "You" if sender == "user" else "Jarvis"
        new_message = f"[{timestamp}] {prefix}: {message}\n\n"
        self.chat_text = self.chat_label.text + new_message
        self.chat_label.text = self.chat_text
        self.chat_scroll.scroll_y = 0

        # Store in chat history
        chat_history_manager.add_message(message, sender)

        # Store for copy/paste
        self.messages.append({
            'message': message,
            'sender': sender,
            'timestamp': timestamp,
            'full_text': f"[{timestamp}] {prefix}: {message}"
        })

    def toggle_voice(self, instance):
        """Toggle voice mode (feature 55)"""
        if speech_recognition.is_listening:
            speech_recognition.stop_listening()
            self.voice_btn.text = "🎤 Voice OFF"
            self.status_text = "Voice OFF"
            wake_word_detector.stop_listening()
        else:
            speech_recognition.start_listening()
            self.voice_btn.text = "🎤 Voice ON"
            self.status_text = "Voice ON - Listening..."
            wake_word_detector.start_listening(
                callback=self._on_wake_word_detected
            )

    def _on_wake_word_detected(self, text: str):
        """Handle wake word detection from wake word detector"""
        try:
            if text and "jarvis" in text.lower():
                logger.info("Wake word 'Jarvis' detected via detector", feature="ui_chat_screen")
                if not speech_recognition.is_listening:
                    speech_recognition.start_listening()
                    self.voice_btn.text = "🎤 Voice ON"
                    self.status_text = "Voice ON - Listening..."
                # Add the detected wake word to chat history
                self.add_message("Sun raha hoon... suniye kya?", "jarvis")
        except Exception as e:
            logger.error(f"Wake word handler error: {e}", feature="ui_chat_screen")

    def go_to_doctor(self, instance):
        """Go to doctor screen"""
        self.manager.current = 'doctor'

    def go_to_settings(self, instance):
        """Go to settings screen"""
        self.manager.current = 'settings'

    def minimize(self, instance):
        """Minimize Jarvis to background"""
        background_service.start()
        self.status_text = "Minimized - Background running"

    def go_to_feature_request(self, instance):
        """Go to feature request screen"""
        self.manager.current = 'feature_request'

    def go_to_backup(self, instance):
        """Go to backup screen"""
        self.manager.current = 'backup'

    def go_to_translator(self, instance):
        """Go to translator screen"""
        self.manager.current = 'translator'

    def go_to_music(self, instance):
        """Go to music screen"""
        self.manager.current = 'music'

    def go_to_news(self, instance):
        """Go to news screen"""
        self.manager.current = 'news'

    def go_to_maps(self, instance):
        """Go to maps screen"""
        self.manager.current = 'maps'

    def go_to_bluetooth_chat(self, instance):
        """Go to bluetooth chat screen"""
        self.manager.current = 'bluetooth_chat'

    def go_to_kajal(self, instance):
        """Go to kajal screen"""
        self.manager.current = 'kajal'

    def go_to_emergency(self, instance):
        """Go to emergency screen"""
        self.manager.current = 'emergency'

    def go_to_survival(self, instance):
        """Go to survival screen"""
        self.manager.current = 'survival'

    def go_to_offline_maps(self, instance):
        """Go to offline maps screen"""
        self.manager.current = 'offline_maps'

    def go_to_chat_analysis(self, instance):
        """Go to chat analysis screen (feature 24)"""
        self.manager.current = 'chat_analysis'

    def go_to_chat_history_list(self, instance):
        """Go to chat history list screen (feature 24)"""
        self.manager.current = 'chat_history_list'

    def clear_chat(self, instance):
        """Clear current chat display and history"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text="Clear current chat session?", size_hint_y=None, height=dp(40)))

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(10))
        yes_btn = Button(text="Yes, Clear")
        no_btn = Button(text="Cancel")
        btn_layout.add_widget(yes_btn)
        btn_layout.add_widget(no_btn)
        content.add_widget(btn_layout)

        popup = Popup(title="Clear Chat", content=content, size_hint=(0.8, 0.3))

        def on_yes(btn):
            chat_history_manager.clear_current_session()
            self.chat_label.text = "Chat cleared. Start a new conversation."
            self.messages = []
            self.chat_text = ""
            popup.dismiss()

        yes_btn.bind(on_press=on_yes)
        no_btn.bind(on_press=popup.dismiss)

        popup.open()

    def update_data_meter(self, dt):
        """Update data usage meter"""
        try:
            limit_status = data_limit_manager.get_limit_status()
            self.data_meter.max = limit_status['limit_mb']
            self.data_meter.value = limit_status['used_mb']
            self.data_label.text = f"Data: {limit_status['used_mb']}MB / {limit_status['limit_mb']}MB ({limit_status['percentage']}%)"
        except Exception as e:
            logger.error(f"Failed to update data meter: {e}", feature="ui_chat_screen")

    def on_leave(self):
        """Called when leaving chat screen - save scroll position"""
        pass

    def on_enter(self):
        """Called when entering chat screen"""
        # Ensure voice button state is correct
        if speech_recognition.is_listening:
            self.voice_btn.text = "🎤 Voice ON"
        else:
            self.voice_btn.text = "🎤 Voice OFF"