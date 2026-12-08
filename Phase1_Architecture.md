# Phase 1 Architecture - Jarvis Android AI Assistant

## Project Overview
- **Name**: Jarvis
- **Platform**: Android-only (Python + Kivy + Buildozer)
- **Target Device**: Realme Narzo 90x 5G (5GB usable RAM)
- **Language**: Python-only (strict rule)
- **Model**: 3B-4B parameter 4-bit quantized GGUF (Qwen2.5-3B-Instruct or Llama-3.2-3B-Instruct)

## Core Architecture Principles
1. Python-only implementation
2. 5GB RAM optimization (lightweight, no heavy libraries)
3. Self-healing system (no crashes)
4. Modular file structure (each file < 300 lines)
5. Guard file: guides.json (in-built, code-protected)

## Phase 1 Goals
1. Project structure and module mapping
2. Guard file implementation (guides.json)
3. Core modules setup
4. Basic UI framework
5. Logging and error handling system
6. Self-healing system foundation

## Module Structure

```
jarvis_python/
├── main.py                 # App entry point
├── guides.json             # Guard file (in-built)
├── config/
│   ├── __init__.py
│   ├── settings.py         # App settings and constants
│   └── data_limits.py      # Data limit management
├── core/
│   ├── __init__.py
│   ├── jarvis.py           # Main Jarvis class
│   ├── audio_handler.py    # Audio input/output with AEC
│   ├── speech_recognition.py # Voice command recognition
│   └── text_to_speech.py   # Android TTS integration
├── ui/
│   ├── __init__.py
│   ├── main_screen.py      # Main chat interface
│   ├── settings_screen.py  # Settings page
│   ├── doctor_screen.py    # Jarvis Doctor (self-healing)
│   └── debug_page.py       # Debug and error logging
├── services/
│   ├── __init__.py
│   ├── background_service.py # Foreground service
│   ├── overlay_manager.py    # Overlay management
│   ├── self_healing.py       # Self-healing system
│   └── data_tracker.py       # Data usage tracking
├── models/
│   ├── __init__.py
│   ├── llm_model.py         # GGUF model loader
│   └── memory.py            # Memory file management
├── utils/
│   ├── __init__.py
│   ├── logger.py            # Logging system
│   ├── permissions.py       # Permission handler
│   └── file_manager.py      # File operations
└── data/
    ├── __init__.py
    ├── chat_history.json    # Chat storage
    └── settings.json        # User settings
```

## Core Components

### 1. guides.json (Guard File)
- **Purpose**: In-built knowledge base
- **Protection**: Code word protected
- **Content**: Survival guides, emergency info, offline knowledge
- **Access**: Via interface with code word unlock

### 2. Self-Healing System (self_healing.py)
- **Global Error Catcher**: Catches all errors with time, feature name, Hindi reason
- **Auto-Retry**: 3 retries with 2-second gap per failed feature
- **Safe Mode**: Disables failed features to prevent crashes
- **Jarvis Doctor Page**: Visual health report with green/red indicators
- **Auto-Fix Button**: Attempts to fix bugs automatically

### 3. Logging System (utils/logger.py)
- **DebugLog**: Local error storage with timestamps
- **Simple Hindi Reasons**: Error explanations in Hindi
- **Crash Prevention**: Prevents app from crashing on errors
- **Error Screens**: Shows error message without crashing

### 4. Audio Handler (core/audio_handler.py)
- **Android APIs**: AcousticEchoCanceler, NoiseSuppressor
- **Barge-In Detection**: Smart interruption handling
- **TTS Integration**: Android Text-to-Speech (no pyttsx3/pygame)
- **Bluetooth Support**: Earphone/mic support

### 5. Background Service (services/background_service.py)
- **Foreground Service**: "JarvisBackgroundService" with notification
- **Minimize Behavior**: Continues working in background
- **Swipe Up Behavior**: Automatically stops on swipe up
- **Stop Button**: Manual stop functionality
- **Battery Optimization**: Handles battery optimization restrictions

### 6. Data Limit Manager (config/data_limits.py)
- **Daily Limit**: User-set limit (default 1GB)
- **Usage Tracking**: Tracks all data usage (chat, downloads, updates)
- **Live Meter**: Progress bar showing usage
- **Smart Control**: 80% warning, 100% pause
- **Auto Daily Reset**: Resets at 00:00
- **Data Saver Mode**: Low quality downloads when enabled

### 7. LLM Model (models/llm_model.py)
- **Model**: Qwen2.5-3B-Instruct or Llama-3.2-3B-Instruct (4-bit quantized)
- **Size**: ~2.2GB
- **Location**: External master folder (separate from app)
- **Loading**: Loaded from external folder for backup feature

### 8. UI Framework (Kivy)
- **Main Screen**: Chat interface with voice mode button
- **Doctor Screen**: Self-healing health report
- **Settings Screen**: Configuration options
- **Debug Page**: Error logs and crash reports
- **Overlay Icon**: Siri-like icon in corner (yellow, draggable)

## Key Features to Implement in Phase 1

1. ✅ **Project Structure** - Complete folder hierarchy
2. ✅ **Guard File** - guides.json with code word protection
3. ✅ **Logging System** - DebugLog with Hindi error messages
4. ✅ **Self-Healing Foundation** - Error catching and retry mechanism
5. ✅ **Basic UI** - Main screen with chat interface
6. ✅ **Audio Handler** - Android TTS integration
7. ✅ **Background Service** - Foreground service setup
8. ✅ **Data Tracker** - Basic data usage tracking

## Pending Features (Phase 2+)
- Pen Drive Backup
- Emergency AI (offline)
- Feature Request Box + AI Auto-Builder
- Auto-Updater
- Internet Data Limit Manager
- Bluetooth Chat
- Navigation
- Music Player
- News Alerts
- And 40+ more features

## Testing Strategy (Phase 1)
1. Test all modules independently
2. Verify error handling prevents crashes
3. Test background service behavior
4. Validate data tracker accuracy
5. Test TTS integration
6. Ensure all files < 300 lines

## File Size Limits
- Each module file: ≤ 300 lines
- Total codebase: Lightweight for 5GB RAM
- No heavy libraries
- No external dependencies that could crash

## Safety Rules (Always Follow)
1. No crashes - use try-catch everywhere
2. Clear, simple, lightweight code
3. Ask for permissions before any action
4. Hindi explanations for users
5. Error screens instead of crashes
6. 3-Fail Rule: If build fails 3+ times, skip feature
7. Save failed features to pending_features.json
8. Complete other features first, retry later