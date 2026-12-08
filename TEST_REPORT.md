# Jarvis Test Report

## 8-Way Testing Checklist
1. Voice wake word "Jarvis" -> on until "band ho jao"
2. Text chat send/receive
3. Offline question -> guide fact / pakka nahi
4. Memory file read/write
5. Background minimize -> service running; swipe-up -> stops
6. Data limit meter + 80/100 warnings
7. Doctor page status + Auto Fix
8. Kajal chat + wallet

## Result
Pending device test on Realme Narzo 90x 5G.

## Transfer Summary
- Structure: jarvis_python/{app,ui,services,data,utils,overlays}; kajal_python
- Key modules: voice, brain, memory, chat_history, self_heal, updater, data_limit, background, siri_icon, maps, survival, bluetooth_chat, music, news, ethics, ai_helpline, pending_features
- Guide: guides.json inbuilt guard
- Build: buildozer.spec (GitHub Actions)