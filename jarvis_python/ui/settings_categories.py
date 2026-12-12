"""
Settings Categories Data
General/Data/Audio/Features/Permissions/Guide option definitions
(settings_screen.py se split).
"""

SETTINGS_CATEGORIES = {
    "general": {
        "title": "General Settings",
        "description": "Basic app settings",
        "options": [
            {
                "key": "language",
                "label": "Language",
                "type": "select",
                "options": ["hindi_english", "hindi", "english"],
                "default": "hindi_english"
            },
            {
                "key": "voice_mode",
                "label": "Voice Mode",
                "type": "toggle",
                "default": True
            },
            {
                "key": "chat_mode",
                "label": "Chat Mode",
                "type": "toggle",
                "default": True
            },
            {
                "key": "auto_response",
                "label": "Auto Response",
                "type": "toggle",
                "default": True
            },
            {
                "key": "theme",
                "label": "Theme",
                "type": "select",
                "options": ["dark", "light", "system"],
                "default": "dark"
            },
            {
                "key": "notification_enabled",
                "label": "Notifications",
                "type": "toggle",
                "default": True
            },
            {
                "key": "logging_enabled",
                "label": "Logging",
                "type": "toggle",
                "default": True
            },
            {
                "key": "self_healing_enabled",
                "label": "Self-Healing",
                "type": "toggle",
                "default": True
            },
            {
                "key": "auto_retry_enabled",
                "label": "Auto-Retry",
                "type": "toggle",
                "default": True
            }
        ]
    },
    "data": {
        "title": "Data Settings",
        "description": "Internet and data usage settings",
        "options": [
            {
                "key": "data_limit_enabled",
                "label": "Data Limit",
                "type": "toggle",
                "default": True
            },
            {
                "key": "data_saver_mode",
                "label": "Data Saver Mode",
                "type": "toggle",
                "default": False
            },
            {
                "key": "daily_data_limit_mb",
                "label": "Daily Limit (MB)",
                "type": "number",
                "default": 1024
            }
        ]
    },
    "audio": {
        "title": "Audio Settings",
        "description": "Voice and audio configuration",
        "options": [
            {
                "key": "tts_voice",
                "label": "TTS Voice",
                "type": "select",
                "options": ["default", "male", "female"],
                "default": "default"
            },
            {
                "key": "tts_rate",
                "label": "Speech Rate",
                "type": "slider",
                "min": 0.5,
                "max": 2.0,
                "default": 1.0
            },
            {
                "key": "tts_pitch",
                "label": "Speech Pitch",
                "type": "slider",
                "min": 0.5,
                "max": 2.0,
                "default": 1.0
            },
            {
                "key": "wake_word_enabled",
                "label": "Wake Word Detection",
                "type": "toggle",
                "default": True
            },
            {
                "key": "wake_word_sensitivity",
                "label": "Wake Word Sensitivity",
                "type": "slider",
                "min": 0.1,
                "max": 1.0,
                "default": 0.5
            },
            {
                "key": "custom_wake_word",
                "label": "Custom Wake Word",
                "type": "text",
                "default": ""
            },
            {
                "key": "barge_in_enabled",
                "label": "Barge-In (Interrupt TTS)",
                "type": "toggle",
                "default": True
            },
            {
                "key": "bluetooth_audio_enabled",
                "label": "Bluetooth Audio Routing",
                "type": "toggle",
                "default": True
            },
            {
                "key": "aec_enabled",
                "label": "Acoustic Echo Cancellation",
                "type": "toggle",
                "default": True
            },
            {
                "key": "noise_suppression_enabled",
                "label": "Noise Suppression",
                "type": "toggle",
                "default": True
            }
        ]
    },
    "features": {
        "title": "Features",
        "description": "Enable/disable features",
        "options": [
            {
                "key": "emergency_ai",
                "label": "Emergency AI",
                "type": "toggle",
                "default": True
            },
            {
                "key": "pen_drive_backup",
                "label": "Pen Drive Backup",
                "type": "toggle",
                "default": False
            },
            {
                "key": "background_chat",
                "label": "Background Chat",
                "type": "toggle",
                "default": False
            },
            {
                "key": "music_player",
                "label": "Music Player",
                "type": "toggle",
                "default": False
            },
            {
                "key": "news_alerts",
                "label": "News Alerts",
                "type": "toggle",
                "default": False
            },
            {
                "key": "navigation",
                "label": "Navigation",
                "type": "toggle",
                "default": False
            },
            {
                "key": "translator",
                "label": "Translator",
                "type": "toggle",
                "default": False
            },
            {
                "key": "weather",
                "label": "Weather",
                "type": "toggle",
                "default": False
            }
        ]
    },
    "permissions": {
        "title": "Permissions",
        "description": "Android permissions",
        "options": []
    },
    "guide": {
        "title": "Guide Access",
        "description": "Access to guides.json guard file",
        "options": [
            {
                "key": "guide_code_word",
                "label": "Guide Code Word",
                "type": "password",
                "default": "jarvis123"
            },
            {
                "key": "guide_access",
                "label": "Access Guide",
                "type": "button",
                "action": "open_guide"
            }
        ]
    }
}
