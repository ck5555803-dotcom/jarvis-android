"""
Permissions Handler Module

Manages Android permissions required by Jarvis.
Sirf Python desktop testing ke liye simplified - Android par actual permissions.
"""

import os
import json
from typing import Dict, Any, List
from utils.logger import logger_info, logger_error


class PermissionHandler:
    """Handles Android permissions for Jarvis"""
    
    def __init__(self):
        self.permissions_file = "data/permissions.json"
        self.required_permissions = [
            "RECORD_AUDIO",       # For voice commands and TTS
            "INTERNET",          # For internet features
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
            logger_error(f"Error loading permissions: {e}", "permissions")
        return {perm: False for perm in self.required_permissions}
    
    def save_permissions(self) -> bool:
        """Save permissions status to file"""
        try:
            os.makedirs(os.path.dirname(self.permissions_file), exist_ok=True)
            with open(self.permissions_file, 'w', encoding='utf-8') as f:
                json.dump(self.granted_permissions, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            logger_error(f"Error saving permissions: {e}", "permissions")
            return False
    
    def check_permission(self, permission: str) -> bool:
        """Check if a permission is granted"""
        return self.granted_permissions.get(permission, False)
    
    def get_missing_permissions(self) -> List[str]:
        """Get list of missing permissions"""
        return [perm for perm in self.required_permissions if not self.granted_permissions.get(perm, False)]
    
    def get_missing_permissions_simple(self) -> List[str]:
        """Get missing permissions in simple Hindi"""
        missing = self.get_missing_permissions()
        permission_names = {
            "RECORD_AUDIO": "Microphone",
            "INTERNET": "Internet",
            "READ_PHONE_STATE": "Phone State",
            "WRITE_EXTERNAL_STORAGE": "Storage",
            "ACCESS_FINE_LOCATION": "Location",
            "REQUEST_INSTALL_PACKAGES": "Install Apps"
        }
        missing_simple = []
        for perm in missing:
            if perm in permission_names:
                missing_simple.append(permission_names[perm])
        return missing_simple
    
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
            logger_error(f"Error resetting permissions: {e}", "permissions")
            return False


# Global permission handler instance
permission_handler = PermissionHandler()