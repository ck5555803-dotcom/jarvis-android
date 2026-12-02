#!/usr/bin/env python3
"""Phone Control - Calls, SMS, apps. NO DELETE permission."""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class PhoneController:
    """Control phone features without delete permission"""
    
    def __init__(self):
        self.context = None
        self._init_context()
    
    def _init_context(self):
        try:
            from android import activity
            self.context = activity
        except Exception as e:
            logger.error(f"Context init failed: {e}")
    
    def make_call(self, phone_number: str) -> bool:
        """Make a phone call"""
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            Uri = autoclass('android.net.Uri')
            
            intent = Intent(Intent.ACTION_CALL)
            intent.setData(Uri.parse(f"tel:{phone_number}"))
            self.context.startActivity(intent)
            logger.info(f"Calling {phone_number}")
            return True
        except Exception as e:
            logger.error(f"Call failed: {e}")
            return False
    
    def send_sms(self, phone_number: str, message: str) -> bool:
        """Send SMS"""
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            Uri = autoclass('android.net.Uri')
            
            intent = Intent(Intent.ACTION_SENDTO)
            intent.setData(Uri.parse(f"smsto:{phone_number}"))
            intent.putExtra("sms_body", message)
            self.context.startActivity(intent)
            logger.info(f"SMS to {phone_number}")
            return True
        except Exception as e:
            logger.error(f"SMS failed: {e}")
            return False
    
    def open_app(self, package_name: str) -> bool:
        """Open an app by package name"""
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            PackageManager = autoclass('android.content.pm.PackageManager')
            
            pm = self.context.getPackageManager()
            intent = pm.getLaunchIntentForPackage(package_name)
            if intent:
                self.context.startActivity(intent)
                logger.info(f"Opened app: {package_name}")
                return True
            logger.warning(f"App not found: {package_name}")
            return False
        except Exception as e:
            logger.error(f"Open app failed: {e}")
            return False
    
    def open_url(self, url: str) -> bool:
        """Open URL in browser"""
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            Uri = autoclass('android.net.Uri')
            
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            self.context.startActivity(intent)
            return True
        except Exception as e:
            logger.error(f"Open URL failed: {e}")
            return False
    
    def get_installed_apps(self) -> list:
        """Get list of installed apps"""
        try:
            from jnius import autoclass
            PackageManager = autoclass('android.content.pm.PackageManager')
            pm = self.context.getPackageManager()
            packages = pm.getInstalledApplications(PackageManager.GET_META_DATA)
            apps = []
            for pkg in packages:
                apps.append({
                    'name': pm.getApplicationLabel(pkg),
                    'package': pkg.packageName
                })
            return apps
        except Exception as e:
            logger.error(f"Failed to get apps: {e}")
            return []
    
    # Explicitly NO delete methods - security feature
    def delete_file(self, path: str) -> bool:
        """BLOCKED: Delete not allowed without permission"""
        logger.warning("Delete operation blocked - no delete permission")
        return False
    
    def delete_contact(self, contact_id: str) -> bool:
        """BLOCKED: Delete not allowed"""
        logger.warning("Delete operation blocked")
        return False
    
    def uninstall_app(self, package_name: str) -> bool:
        """BLOCKED: Uninstall not allowed"""
        logger.warning("Uninstall blocked - no delete permission")
        return False