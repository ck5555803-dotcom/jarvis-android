# Jarvis Android (Python/Kivy/Buildozer) Implementation Plan

## Goal
Build an Android-only AI assistant "Jarvis" (plus companion "Kajal" earning app) using only Python, Kivy, Buildozer, targeting 5GB RAM, offline-first, with self-healing, auto-update, data limits, background service, and "Perfect Good AI" ethics rules.

## Constraints
- Python only (no Java/Kotlin unless Buildozer-required); Android APK via Buildozer on PC, never on phone.
- 5GB RAM target; 3B-4B 4-bit GGUF model (~2.2GB) via llama.cpp, external master folder for model+guide.json.
- Files <300 lines each (modules).
- guide.json inbuilt guard file; code-word lock (set once).
- Android TTS only (no pyttsx3/pygame).
- Every module wrapped in try-catch; crash screen shows error text instead of closing.

## Phase Plan (confirm each before next)

### Phase 1 — Architecture + Skeleton
- Project layout: `jarvis_python/` with modules (<300 lines): app.py, ui/, services/, ai/, data/, utils/, overlays/.
- Kivy app entry, basic chat window default on launch, voice toggle button.
- Inbuilt guide.json loading + guard (code word lock).
- External master folder config (model + guide) for 1-folder backup/share.
- Android permissions scaffold.

### Phase 2 — Voice & AEC
- Android AcousticEchoCanceler, NoiseSuppressor, Barge-in detection via Python.
- Wake word "Jarvis" → stay on until "band ho jao"; manual ON button.
- Earphone + Bluetooth earbud support; fallback to speaker/mic.
- Android TTS responses; Hindi/English/Hinglish handling; humorous + "Sir/Madam/Miss".

### Phase 3 — Offline Brain + External Knowledge
- 3B-4B 4-bit GGUF via llama.cpp; external guide.json facts; zip knowledge.
- "Pakka na ho → pakka nahi" guard; 2-source consensus; helpline.

### Phase 4 — Memory, Chat History, Features
- Memory file user-controlled; chat history analyze button; copy/cut/paste.
- Rename AI; memory/music folder selection with subfolder choice; "+" add folder.
- Text chat + voice chat; default chat window.

### Phase 5 — Self-Healing + Jarvis Doctor
- Global error catcher → DebugLog (time, feature, Hindi reason).
- Auto-retry 3x/2s; safe-mode disable; no crash.
- Doctor page: green/red status, Auto Fix, Health Report.
- Feature request box → feature_requests.json (AI-ready format, 2 sectors Jarvis/Kajal).
- pending_features.json on 3-fail.

### Phase 6 — Auto-Updater
- GitHub Releases version check; user prompt; download + install via REQUEST_INSTALL_PACKAGES.
- Build via GitHub Actions only.

### Phase 7 — Data Limit Manager
- Daily limit (default 1GB) per Jarvis/Kajal; data_usage.json; live meter; 80%/100% warnings; auto-pause; daily reset 00:00; Data Saver mode.

### Phase 8 — Background Service
- Foreground service "JarvisBackgroundService"; notification with Open/STOP.
- Swipe-up recent-clear → service stops, no auto-restart.
- STOP button; battery optimization prompt; minimize button in app.
- Light: only overlay/voice/download in background.

### Phase 9 — Overlay / Siri-like Icon
- Top-right yellow animated icon, draggable, larger in drag mode, persists until screen off/AI off.

### Phase 10 — Maps/Navigation/Survival
- Offline GPS maps (chunked), turn-by-turn voice nav, GPS-less star nav, survival guide, panic mode, doomsday mode, nuclear/radiation, shelter, device safety advisor.

### Phase 11 — Bluetooth Chat + Conference
- Bluetooth device discovery by name, tap-to-connect chat, conference.

### Phase 12 — Music
- Library shuffle + mood mode; multi-folder selection.

### Phase 13 — News/Alerts/Emergency
- News + govt emergency alerts; emergency AI offline.

### Phase 14 — Good AI Ethics (Perfect Good Jarvis)
- Pre-action 3-question check, permission rule, Aapad Dharma, no lying, learn from mistakes, Sir/Madam/Miss, user-first, data/battery restraint, nightly self-review, sabka bhala.

### Phase 15 — Kajal (Cloud Chat App)
- Chat-only, wallet (2 parts: Jarvis money + user UPI send), legal-only earning, currency convert cheapest, Kajal health in Doctor page, separate data limit.

### Phase 16 — AI Helpline
- On 3-fail, query free agents (DeepSeek, Gemini 2.5 flash, Nemotron, Qwen) in order; save ai_suggestions.json one at a time; auto-delete on fail/success; 1-line summary in Doctor history; privacy guard (only error text + feature name, user permission, strip private); data-limit aware.

### Phase 17 — Pending Features & 3-Fail Rule
- pending_features.json; side-track failing features; revisit after all others done.

### Phase 18 — Debug Page
- Crashes/ANRs/logcat, USB debug access.

### Phase 19 — 8-Way Testing + Report + Transfer Summary
- 8 test scenarios; Test Result Report; Detailed Transfer Summary with file structure.

## Validation
- Lint/typecheck per project setup; Android build via GitHub Actions; manual device test on Realme Narzo 90x 5G.

## Open questions
- Exact Buildozer spec/Python version; model file sourcing; guide.json schema. To be resolved per phase.
