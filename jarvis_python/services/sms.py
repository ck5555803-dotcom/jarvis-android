"""
SMS Module
Send SMS messages
Part of feature: Phone Bridge (Feature 41)
"""

import os
from typing import Dict, Any, List, Optional
from utils.logger import logger
from core.android_bridge import open_url, IS_ANDROID


class SMS:
    """SMS sending and management."""

    @staticmethod
    def send_sms(phone: str, message: str) -> Dict[str, Any]:
        """Send SMS to phone number"""
        try:
            if not IS_ANDROID:
                return {
                    "success": False,
                    "message": "SMS sirf Android phone par hi bhej sakte hain."
                }

            # Android SMS requires explicit intent - opening message composition
            # User can then send it
            url = f"sms:{phone}?body={message}"
            success = open_url(url)

            return {
                "success": success,
                "message": "SMS composition screen khola gaya. User message bhejenge."
            }
        except Exception as e:
            logger.error(f"Failed to send SMS to {phone}: {e}", feature="sms")
            return {
                "success": False,
                "error": str(e),
                "message": "SMS bhejne me error aaya."
            }


# Global instance
sms = SMS()