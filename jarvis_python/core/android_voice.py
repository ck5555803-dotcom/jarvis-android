"""
Android Voice Bridge (pyjnius gateway) — awaaz + background service
TTS (feature 59), SpeechRecognizer, JarvisBg foreground service (Part 5).
Callback wale Java helpers: com.jarvis.ai.JarvisTTS / JarvisSpeech.
"""

from typing import Optional
from utils.logger import logger
from core.android_core import IS_ANDROID, _cls, get_activity, get_context


SPEECH_IDLE, SPEECH_LISTENING, SPEECH_DONE, SPEECH_ERROR = 0, 1, 2, 3


def speech_start(language: str = "hi-IN") -> bool:
    """Android SpeechRecognizer se sunna shuru karo (Java helper)"""
    if not IS_ANDROID:
        return False
    try:
        return bool(_cls("com.jarvis.ai.JarvisSpeech").start(get_context(), str(language)))
    except Exception as e:
        logger.error(f"speech_start fail: {e}", feature="android_bridge")
        return False


def speech_state() -> int:
    """0 idle, 1 sun raha, 2 ho gaya, 3 error"""
    if not IS_ANDROID:
        return SPEECH_IDLE
    try:
        return int(_cls("com.jarvis.ai.JarvisSpeech").getState())
    except Exception:
        return SPEECH_IDLE


def speech_poll() -> Optional[str]:
    """Result taiyar ho to text, warna None"""
    if not IS_ANDROID:
        return None
    try:
        result = _cls("com.jarvis.ai.JarvisSpeech").pollResult()
        return str(result) if result is not None else None
    except Exception:
        return None


def speech_cancel() -> bool:
    """Sunna band karo, result discard"""
    if not IS_ANDROID:
        return False
    try:
        _cls("com.jarvis.ai.JarvisSpeech").cancel()
        return True
    except Exception as e:
        logger.error(f"speech_cancel fail: {e}", feature="android_bridge")
        return False


BG_SERVICE_NAME = "JarvisBg"


def _bg_service_class():
    ctx = get_context()
    package = str(ctx.getPackageName())
    return _cls(package + ".Service" + BG_SERVICE_NAME)


def start_bg_service() -> bool:
    """Foreground background-service chalu karo (Part 5, spec me :foreground)"""
    if not IS_ANDROID:
        return False
    try:
        service = _bg_service_class()
        service.start(get_activity(), "")
        return True
    except Exception as e:
        logger.error(f"start_bg_service fail: {e}", feature="android_bridge")
        return False


def stop_bg_service() -> bool:
    """Service ko band karne ka ishara bhejo (service khud status file dekh kar rukta hai)"""
    if not IS_ANDROID:
        return False
    try:
        ctx = get_context()
        Intent = _cls("android.content.Intent")
        intent = Intent(ctx, _bg_service_class())
        ctx.stopService(intent)
        return True
    except Exception as e:
        logger.error(f"stop_bg_service fail: {e}", feature="android_bridge")
        return False


def bg_service_running() -> bool:
    """Kya JarvisBg service asal me chal raha hai (ActivityManager se)"""
    if not IS_ANDROID:
        return False
    try:
        ctx = get_context()
        package = str(ctx.getPackageName())
        target = package + ".Service" + BG_SERVICE_NAME
        manager = ctx.getSystemService("activity")
        for info in manager.getRunningServices(100):
            if str(info.service.getClassName()) == target:
                return True
        return False
    except Exception as e:
        logger.error(f"bg_service_running fail: {e}", feature="android_bridge")
        return False
