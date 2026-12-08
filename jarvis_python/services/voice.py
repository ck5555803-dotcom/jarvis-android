import os

try:
    from jnius import autoclass
    from android.media import AudioRecord
    ANDROID = True
except Exception:
    ANDROID = False

class VoiceService:
    def __init__(self):
        self.listening = False
        self.aec_enabled = True

    def speak(self, text, lang="en"):
        try:
            if ANDROID:
                TTS = autoclass("android.speech.tts.TextToSpeech")
                # placeholder: actual context binding in app layer
                pass
            else:
                print("TTS:", text)
        except Exception as e:
            print("speak error", e)

    def start_listen(self, callback):
        try:
            self.listening = True
            # AEC / NoiseSuppressor setup placeholder
            if callback:
                callback("listening started")
        except Exception as e:
            self.listening = False
            print("listen error", e)

    def stop_listen(self):
        self.listening = False

    def enable_aec(self):
        self.aec_enabled = True

    def disable_aec(self):
        self.aec_enabled = False