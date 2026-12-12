"""
Android Bridge (pyjnius gateway) — device controls
Clipboard (feature 25), app intents (feature 35), volume, torch, battery.
Awaaz (TTS/speech) aur background service: core/android_voice.py
(yahan re-export hote hain taaki purane imports chalte rahen).
Desktop par har function safe False/None deta hai.
"""

from typing import Optional
from utils.logger import logger
from core.android_core import IS_ANDROID, _cls, get_activity, get_context, toast


def clipboard_copy(text: str) -> bool:
    """Clipboad par text rakho (feature 25)"""
    if not IS_ANDROID:
        return False
    try:
        ctx = get_context()
        Context = _cls("android.content.Context")
        ClipData = _cls("android.content.ClipData")
        manager = ctx.getSystemService(Context.CLIPBOARD_SERVICE)
        manager.setPrimaryClip(ClipData.newPlainText("jarvis", str(text)))
        return True
    except Exception as e:
        logger.error(f"clipboard_copy fail: {e}", feature="android_bridge")
        return False


def clipboard_paste() -> Optional[str]:
    """Clipboard se text padho (feature 25)"""
    if not IS_ANDROID:
        return None
    try:
        ctx = get_context()
        Context = _cls("android.content.Context")
        manager = ctx.getSystemService(Context.CLIPBOARD_SERVICE)
        clip = manager.getPrimaryClip()
        if clip is None or clip.getItemCount() == 0:
            return ""
        text = clip.getItemAt(0).getText()
        return str(text) if text is not None else ""
    except Exception as e:
        logger.error(f"clipboard_paste fail: {e}", feature="android_bridge")
        return None


def _start_intent(intent) -> bool:
    act = get_activity()
    if act is None:
        return False
    Intent = _cls("android.content.Intent")
    intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    act.startActivity(intent)
    return True


def open_app(package_name: str) -> bool:
    """App kholo uske package naam se (feature 35)"""
    if not IS_ANDROID:
        return False
    try:
        ctx = get_context()
        intent = ctx.getPackageManager().getLaunchIntentForPackage(package_name)
        if intent is None:
            return False
        return _start_intent(intent)
    except Exception as e:
        logger.error(f"open_app fail: {e}", feature="android_bridge")
        return False


def open_dial(number: str = "") -> bool:
    """Dialer kholo (number ho to wahi bhar do, call kabhi khud nahi)"""
    if not IS_ANDROID:
        return False
    try:
        Intent = _cls("android.content.Intent")
        Uri = _cls("android.net.Uri")
        intent = Intent(Intent.ACTION_DIAL, Uri.parse("tel:" + str(number)))
        return _start_intent(intent)
    except Exception as e:
        logger.error(f"open_dial fail: {e}", feature="android_bridge")
        return False


def open_url(url: str) -> bool:
    """Browser me URL kholo"""
    if not IS_ANDROID:
        return False
    try:
        Intent = _cls("android.content.Intent")
        Uri = _cls("android.net.Uri")
        intent = Intent(Intent.ACTION_VIEW, Uri.parse(str(url)))
        return _start_intent(intent)
    except Exception as e:
        logger.error(f"open_url fail: {e}", feature="android_bridge")
        return False


def open_app_settings() -> bool:
    """Jarvis ki apni settings screen kholo (battery opt yahin se)"""
    if not IS_ANDROID:
        return False
    try:
        Intent = _cls("android.content.Intent")
        Uri = _cls("android.net.Uri")
        Settings = _cls("android.provider.Settings")
        ctx = get_context()
        intent = Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        Uri.parse("package:" + str(ctx.getPackageName())))
        return _start_intent(intent)
    except Exception as e:
        logger.error(f"open_app_settings fail: {e}", feature="android_bridge")
        return False


def _audio_manager():
    ctx = get_context()
    Context = _cls("android.content.Context")
    return ctx.getSystemService(Context.AUDIO_SERVICE)


def adjust_volume(delta: int) -> Optional[int]:
    """Volume badhao/ghatao, naya level (0..max) return karo"""
    if not IS_ANDROID:
        return None
    try:
        manager = _audio_manager()
        AudioManager = _cls("android.media.AudioManager")
        stream = AudioManager.STREAM_MUSIC
        current = manager.getStreamVolume(stream)
        maximum = manager.getStreamMaxVolume(stream)
        new_level = max(0, min(maximum, current + int(delta)))
        manager.setStreamVolume(stream, new_level, 0)
        return new_level
    except Exception as e:
        logger.error(f"adjust_volume fail: {e}", feature="android_bridge")
        return None


def torch(on: bool) -> bool:
    """Torch (flashlight) ON/OFF — camera permission chahiye ho sakta hai"""
    if not IS_ANDROID:
        return False
    try:
        ctx = get_context()
        Context = _cls("android.content.Context")
        manager = ctx.getSystemService(Context.CAMERA_SERVICE)
        cameras = manager.getCameraIdList()
        if cameras is None or len(cameras) == 0:
            return False
        manager.setTorchMode(str(cameras[0]), bool(on))
        return True
    except Exception as e:
        logger.error(f"torch fail: {e}", feature="android_bridge")
        return False


def battery_level() -> Optional[int]:
    """Battery % (sticky broadcast se)"""
    if not IS_ANDROID:
        return None
    try:
        ctx = get_context()
        Intent = _cls("android.content.Intent")
        IntentFilter = _cls("android.content.IntentFilter")
        intent = ctx.registerReceiver(None, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
        if intent is None:
            return None
        level = intent.getIntExtra("level", -1)
        scale = intent.getIntExtra("scale", 100)
        if level < 0 or scale <= 0:
            return None
        return int(level * 100 / scale)
    except Exception as e:
        logger.error(f"battery_level fail: {e}", feature="android_bridge")
        return None


def battery_optimization_ignored() -> Optional[bool]:
    """Battery Optimization se exempt hai ya nahi (Part 5.5)"""
    if not IS_ANDROID:
        return None
    try:
        ctx = get_context()
        Context = _cls("android.content.Context")
        manager = ctx.getSystemService(Context.POWER_SERVICE)
        return bool(manager.isIgnoringBatteryOptimizations(str(ctx.getPackageName())))
    except Exception as e:
        logger.error(f"battery_optimization_ignored fail: {e}", feature="android_bridge")
        return None


def request_ignore_battery() -> bool:
    """Battery Optimization OFF request screen kholo"""
    if not IS_ANDROID:
        return False
    try:
        Intent = _cls("android.content.Intent")
        Uri = _cls("android.net.Uri")
        Settings = _cls("android.provider.Settings")
        ctx = get_context()
        intent = Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS,
                        Uri.parse("package:" + str(ctx.getPackageName())))
        return _start_intent(intent)
    except Exception as e:
        logger.error(f"request_ignore_battery fail: {e}", feature="android_bridge")
        return False


def tts_init() -> bool:
    """Android TTS engine chalu karo (Java helper)"""
    if not IS_ANDROID:
        return False
    try:
        JarvisTTS = _cls("com.jarvis.ai.JarvisTTS")
        JarvisTTS.init(get_context())
        return True
    except Exception as e:
        logger.error(f"tts_init fail: {e}", feature="android_bridge")
        return False


def tts_speak(text: str, rate: float = 1.0, pitch: float = 1.0, language: str = "hi-IN") -> bool:
    """Android awaaz me bolo (koi pyttsx3 nahi — feature 59)"""
    if not IS_ANDROID:
        return False
    try:
        JarvisTTS = _cls("com.jarvis.ai.JarvisTTS")
        JarvisTTS.init(get_context())
        return bool(JarvisTTS.speak(str(text), float(rate), float(pitch), str(language)))
    except Exception as e:
        logger.error(f"tts_speak fail: {e}", feature="android_bridge")
        return False


def tts_stop() -> bool:
    """Bolna band karo (barge-in ke liye)"""
    if not IS_ANDROID:
        return False
    try:
        _cls("com.jarvis.ai.JarvisTTS").stop()
        return True
    except Exception as e:
        logger.error(f"tts_stop fail: {e}", feature="android_bridge")
        return False


def tts_is_speaking() -> bool:
    """Kya Android TTS abhi bol raha hai"""
    if not IS_ANDROID:
        return False
    try:
        return bool(_cls("com.jarvis.ai.JarvisTTS").isSpeaking())
    except Exception:
        return False

# Re-export for compatibility (these live in this module / android_voice)
try:
    from core.android_voice import (
        SPEECH_IDLE, SPEECH_LISTENING, SPEECH_DONE, SPEECH_ERROR,
        speech_start, speech_state, speech_poll, speech_cancel,
        start_bg_service, stop_bg_service, bg_service_running,
    )
except Exception:
    SPEECH_IDLE, SPEECH_LISTENING, SPEECH_DONE, SPEECH_ERROR = 0, 1, 2, 3
    def speech_start(*a, **k): return False
    def speech_state(*a, **k): return 0
    def speech_poll(*a, **k): return None
    def speech_cancel(*a, **k): return None
    def start_bg_service(*a, **k): return False
    def stop_bg_service(*a, **k): return False
    def bg_service_running(*a, **k): return False
