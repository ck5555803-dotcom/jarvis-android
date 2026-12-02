#!/usr/bin/env python3
"""Clipboard - Copy, Cut, Paste operations"""
import logging

logger = logging.getLogger(__name__)


class ClipboardManager:
    """Android clipboard operations"""
    
    def __init__(self):
        self.clipboard = None
        self._init_clipboard()
    
    def _init_clipboard(self):
        try:
            from jnius import autoclass
            Context = autoclass('android.content.Context')
            from android import activity
            self.clipboard = activity.getSystemService(Context.CLIPBOARD_SERVICE)
            logger.info("Clipboard initialized")
        except Exception as e:
            logger.error(f"Clipboard init failed: {e}")
    
    def copy(self, text: str) -> bool:
        """Copy text to clipboard"""
        try:
            from jnius import autoclass
            ClipData = autoclass('android.content.ClipData')
            clip = ClipData.newPlainText("Jarvis", text)
            self.clipboard.setPrimaryClip(clip)
            logger.info(f"Copied: {text[:30]}...")
            return True
        except Exception as e:
            logger.error(f"Copy failed: {e}")
            return False
    
    def paste(self) -> str:
        """Get text from clipboard"""
        try:
            clip = self.clipboard.getPrimaryClip()
            if clip and clip.getItemCount() > 0:
                return clip.getItemAt(0).getText() or ""
            return ""
        except Exception as e:
            logger.error(f"Paste failed: {e}")
            return ""
    
    def cut(self, text: str) -> bool:
        """Cut = copy + clear (text removed from source by caller)"""
        return self.copy(text)
    
    def has_text(self) -> bool:
        """Check if clipboard has text"""
        try:
            clip = self.clipboard.getPrimaryClip()
            return clip is not None and clip.getItemCount() > 0
        except Exception:
            return False