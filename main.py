#!/usr/bin/env python3
"""
Jarvis AI Assistant - Main Entry Point
Android-only AI Assistant with offline LLM, survival guides, and voice interaction.
"""

import os
import sys
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.absolute()
sys.path.insert(0, str(PROJECT_ROOT))

from kivy.app import App
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.utils import platform

# Import core modules
from jarvis.core.master_folder import MasterFolderManager
from jarvis.core.config import ConfigManager
from jarvis.llm.engine import LlamaCppEngine
from jarvis.llm.memory import MemoryManager
from jarvis.llm.prompt import PromptBuilder, LanguageDetector
from jarvis.llm.translator import OfflineTranslator
from jarvis.llm.chat_analyzer import ChatAnalyzer
from jarvis.core.self_improve import SelfImproveGuard
from jarvis.survival.guides import GuideLoader
from jarvis.voice.tts import AndroidTTS
from jarvis.voice.aec import AECProcessor, BargeInDetector
from jarvis.voice.vad import WebRTCVAD
from jarvis.voice.wake_word import WakeWordDetector
from jarvis.ui.screens.chat import ChatScreen
from jarvis.ui.screens.settings import SettingsScreen
from jarvis.ui.screens.persona import PersonaSetupScreen
from jarvis.ui.screens.chat_history import ChatHistoryScreen
from jarvis.ui.screens.survival import SurvivalScreen
from jarvis.ui.screens.navigation import NavigationScreen
from jarvis.ui.screens.bluetooth_chat import BluetoothChatScreen
from jarvis.ui.widgets.floating_icon import FloatingIcon


class JarvisApp(App):
    """Main Jarvis Application Class"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.master_folder = None
        self.config_manager = None
        self.llm_engine = None
        self.memory_manager = None
        self.guide_loader = None
        self.prompt_builder = None
        self.chat_screen = None
        self.settings_screen = None
        self.persona_screen = None
        self.chat_history_screen = None
        self.floating_icon = None
        self.is_first_run = False
        self.tts_engine = None
        
    def build(self):
        """Build the application UI"""
        logger.info("Building Jarvis App...")
        
        # Initialize master folder manager
        self.master_folder = MasterFolderManager()
        self.master_folder.initialize()
        
        # Initialize config manager
        self.config_manager = ConfigManager(self.master_folder)
        self.config_manager.load()
        
        # Initialize memory manager
        self.memory_manager = MemoryManager(self.master_folder)
        
        # Initialize translator
        self.translator = OfflineTranslator()
        
        # Initialize chat analyzer
        self.chat_analyzer = ChatAnalyzer(self.memory_manager)
        
        # Initialize self-improve guard
        self.self_improve = SelfImproveGuard(self.config_manager.codeword)
        
        # Initialize guide loader
        self.guide_loader = GuideLoader(self.master_folder.guides_path)
        self.guide_loader.load()
        
        # Initialize LLM engine
        self.llm_engine = LlamaCppEngine(
            model_path=str(self.master_folder.model_path) if self.master_folder.model_path else None,
            n_ctx=2048,
            n_threads=4,
            n_batch=128
        )
        if self.master_folder.model_path and self.master_folder.model_path.exists():
            self.llm_engine.load()
        
        # Initialize prompt builder
        self.prompt_builder = PromptBuilder(
            persona=self.config_manager.persona.to_dict(),
            guides_data=self.guide_loader.guides
        )
        
        # Initialize TTS
        persona = self.config_manager.persona
        self.tts_engine = AndroidTTS(
            language=persona.voice_language,
            gender=persona.voice_gender,
            speed=self.config_manager.settings.tts_speed,
            pitch=self.config_manager.settings.tts_pitch
        )
        
        # Initialize AEC
        self.aec_processor = AECProcessor()
        self.barge_in_detector = BargeInDetector()
        self.barge_in_detector.set_callback(self._on_barge_in)
        
        # Initialize VAD
        self.vad = WebRTCVAD(aggressiveness=2)
        
        # Initialize wake word
        self.wake_word = WakeWordDetector(
            wake_word=persona.wake_word,
            model_path=str(self.master_folder.models_path / 'vosk-model') if self.master_folder.models_path else ""
        )
        self.wake_word.initialize()
        self.wake_word.set_callback(self._on_wake_word)
        
        # Check if first run (no persona configured)
        self.is_first_run = not self.config_manager.persona.is_configured()
        
        # Load Kivy language files
        self.load_kv_files()
        
        # Create screens
        self.chat_screen = ChatScreen(name='chat', app=self)
        self.settings_screen = SettingsScreen(name='settings', app=self)
        self.persona_screen = PersonaSetupScreen(name='persona', app=self)
        self.chat_history_screen = ChatHistoryScreen(name='chat_history', app=self)
        self.survival_screen = SurvivalScreen(name='survival', app=self)
        self.navigation_screen = NavigationScreen(name='navigation', app=self)
        self.bluetooth_chat_screen = BluetoothChatScreen(name='bluetooth_chat', app=self)
        
        # Create screen manager
        from kivy.uix.screenmanager import ScreenManager, SlideTransition
        sm = ScreenManager(transition=SlideTransition())
        sm.add_widget(self.chat_screen)
        sm.add_widget(self.settings_screen)
        sm.add_widget(self.persona_screen)
        sm.add_widget(self.chat_history_screen)
        sm.add_widget(self.survival_screen)
        sm.add_widget(self.navigation_screen)
        sm.add_widget(self.bluetooth_chat_screen)
        
        # Start with persona setup if first run, else chat
        if self.is_first_run:
            sm.current = 'persona'
            logger.info("First run detected - showing persona setup")
        else:
            sm.current = 'chat'
            logger.info("Starting with chat screen")
            
        # Initialize floating icon (overlay) - DISABLED for now to prevent GPU crash
        # self.init_floating_icon()
        
        # Schedule guide.json verification
        Clock.schedule_once(self.verify_guides, 1)
        
        return sm
    
    def load_kv_files(self):
        """Load Kivy language files"""
        kv_dir = PROJECT_ROOT / 'jarvis' / 'ui' / 'kv'
        if kv_dir.exists():
            for kv_file in kv_dir.glob('*.kv'):
                Builder.load_file(str(kv_file))
                logger.debug(f"Loaded KV file: {kv_file}")
    
    def init_floating_icon(self):
        """Initialize the floating Siri-like icon (delayed to avoid GPU crash)"""
        if platform == 'android':
            # Delay to let SDL/OpenGL context fully initialize
            Clock.schedule_once(self._start_floating_icon, 3)

    def _start_floating_icon(self, dt):
        """Actually start the floating icon after delay"""
        try:
            self.floating_icon = FloatingIcon(app=self)
            self.floating_icon.start()
            logger.info("Floating icon started")
        except Exception as e:
            logger.error(f"Failed to start floating icon: {e}")
    
    def verify_guides(self, dt):
        """Verify guides.json integrity"""
        try:
            guides_path = self.master_folder.guides_path
            if guides_path.exists():
                import json
                import hmac
                import hashlib
                
                with open(guides_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                seal = data.get('seal', {})
                expected_hmac = seal.get('hmac', '')
                salt = seal.get('salt', '')
                
                # Recompute HMAC
                guides_data = data.get('guides', [])
                content = json.dumps(guides_data, separators=(',', ':'), ensure_ascii=False)
                computed_hmac = hmac.new(
                    salt.encode(),
                    content.encode('utf-8'),
                    hashlib.sha256
                ).hexdigest()
                
                if computed_hmac == expected_hmac:
                    logger.info("guides.json integrity verified successfully")
                else:
                    logger.warning("guides.json HMAC verification FAILED - file may be tampered")
            else:
                logger.warning("guides.json not found in master folder")
        except Exception as e:
            logger.error(f"Guide verification error: {e}")
    
    def on_pause(self):
        """Called when app is paused (backgrounded)"""
        logger.info("App paused")
        return True
    
    def on_resume(self):
        """Called when app is resumed"""
        logger.info("App resumed")
    
    def on_stop(self):
        """Called when app is closing"""
        logger.info("App stopping")
        # if self.floating_icon:
        #     self.floating_icon.stop()
        if self.tts_engine:
            self.tts_engine.shutdown()
        if self.aec_processor:
            self.aec_processor.disable()
        if self.master_folder:
            self.master_folder.cleanup()
    
    def _on_barge_in(self):
        """Handle barge-in: stop TTS and start listening"""
        if self.tts_engine and self.tts_engine.is_speaking:
            self.tts_engine.stop()
            logger.info("Barge-in: TTS stopped")
        if self.chat_screen:
            self.chat_screen.toggle_voice_mode(None)
    
    def _on_wake_word(self):
        """Handle wake word detection"""
        logger.info("Wake word detected")
        if self.chat_screen:
            self.chat_screen.add_message("Yes? I'm listening.", is_user=False)
            if self.tts_engine:
                self.tts_engine.speak("Yes? I'm listening.")


def main():
    """Main entry point"""
    # Set window size for desktop testing
    if platform != 'android':
        Window.size = (400, 700)
    
    app = JarvisApp()
    app.run()


if __name__ == '__main__':
    main()