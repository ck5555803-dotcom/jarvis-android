"""
Permissions Handler Module
Manages Android permissions required by Jarvis
"""

import json
import os
from typing import Dict, Any, List
from config.settings import settings


class PermissionHandler:
    """Handles Android permissions for Jarvis"""

    def __init__(self):
        self.permissions_file = "data/permissions.json"
        self.required_permissions = [
            "RECORD_AUDIO",  # For voice commands and TTS
            "INTERNET",      # For internet features
            "READ_PHONE_STATE",  # For device info
            "WRITE_EXTERNAL_STORAGE",  # For file operations
            "ACCESS_FINE_LOCATION",  # For location features
            "REQUEST_INSTALL_PACKAGES"  # For auto-updates
        ]
        self.granted_permissions = self.load_permissions()

    def load_permissions(self) -> Dict[str, bool]:
        """Load permissions status from file"""
        try:
            if os.path.exists(self.permissions_file):
                with open(self.permissions_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading permissions: {e}")
        return {perm: False for perm in self.required_permissions}

    def save_permissions(self) -> bool:
        """Save permissions status to file"""
        try:
            os.makedirs(os.path.dirname(self.permissions_file), exist_ok=True)
            with open(self.permissions_file, 'w', encoding='utf-8') as f:
                json.dump(self.granted_permissions, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving permissions: {e}")
            return False

    def check_permission(self, permission: str) -> bool:
        """Check if a permission is granted"""
        return self.granted_permissions.get(permission, False)

    def request_permission(self, permission: str) -> bool:
        """Request a permission"""
        try:
            # In actual Android app, this would call requestPermission()
            # For now, we simulate permission request
            result = input(f"Jarvis: {permission} permission chahiye. Allow karein? (yes/no): ").lower()

            if result == 'yes' or result == 'y':
                self.granted_permissions[permission] = True
                return self.save_permissions()

            self.granted_permissions[permission] = False
            return self.save_permissions()
        except Exception as e:
            print(f"Error requesting permission: {e}")
            return False

    def request_all_permissions(self) -> Dict[str, bool]:
        """Request all required permissions"""
        results = {}
        for permission in self.required_permissions:
            print(f"\nJarvis: {permission} permission chahiye.")
            result = input("Allow karein? (yes/no): ").lower()

            if result == 'yes' or result == 'y':
                self.granted_permissions[permission] = True
                results[permission] = True
            else:
                self.granted_permissions[permission] = False
                results[permission] = False

        self.save_permissions()
        return results

    def get_missing_permissions(self) -> List[str]:
        """Get list of missing permissions"""
        return [perm for perm in self.required_permissions if not self.granted_permissions.get(perm, False)]

    def get_missing_permissions_simple(self) -> List[str]:
        """Get missing permissions in Hindi"""
        missing = self.get_missing_permissions()
        missing_simple = []

        permission_names = {
            "RECORD_AUDIO": "Microphone",
            "INTERNET": "Internet",
            "READ_PHONE_STATE": "Phone State",
            "WRITE_EXTERNAL_STORAGE": "Storage",
            "ACCESS_FINE_LOCATION": "Location",
            "REQUEST_INSTALL_PACKAGES": "Install Apps"
        }

        for perm in missing:
            if perm in permission_names:
                missing_simple.append(permission_names[perm])

        return missing_simple

    def request_missing_permissions(self) -> Dict[str, bool]:
        """Request all missing permissions"""
        missing = self.get_missing_permissions()

        if not missing:
            return {perm: True for perm in self.required_permissions}

        print("\nJarvis: Ye permissions chahiye:")
        for perm in missing:
            print(f"- {perm}")

        print("\nJarvis: Allow karein? (yes/no): ")
        result = input().lower()

        if result == 'yes' or result == 'y':
            for perm in missing:
                self.granted_permissions[perm] = True
            self.save_permissions()
            return {perm: True for perm in missing}

        for perm in missing:
            self.granted_permissions[perm] = False
        self.save_permissions()
        return {perm: False for perm in missing}

    def get_permission_status(self) -> Dict[str, Any]:
        """Get detailed permission status"""
        status = {
            "total_permissions": len(self.required_permissions),
            "granted": 0,
            "denied": 0,
            "missing": self.get_missing_permissions(),
            "granted_permissions": {}
        }

        for perm in self.required_permissions:
            is_granted = self.granted_permissions.get(perm, False)
            status["granted_permissions"][perm] = is_granted
            if is_granted:
                status["granted"] += 1
            else:
                status["denied"] += 1

        return status

    def reset_permissions(self) -> bool:
        """Reset all permissions to false"""
        try:
            self.granted_permissions = {perm: False for perm in self.required_permissions}
            return self.save_permissions()
        except Exception as e:
            print(f"Error resetting permissions: {e}")
            return False

    def save_guide_code_word(self, code_word: str) -> bool:
        """Save guide code word"""
        try:
            return settings.set('guide_code_word', code_word)
        except Exception as e:
            print(f"Error saving guide code word: {e}")
            return False

    def verify_guide_code_word(self, code_word: str) -> bool:
        """Verify guide code word"""
        return settings.get('guide_code_word', '') == code_word

    def get_guide_access_status(self) -> Dict[str, Any]:
        """Get guide access status"""
        code_word = settings.get('guide_code_word', 'jarvis123')
        return {
            "code_word_set": len(code_word) > 0,
            "code_word": code_word if len(code_word) > 0 else "Not set"
        }


# Global permission handler instance
permission_handler = PermissionHandler()