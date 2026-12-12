"""
Emergency AI Module
Offline AI assistant that works without internet or electricity
Part of features: Emergency AI (offline), Works without power
"""

import os
import json
import random
from typing import Dict, Any, List, Optional
from datetime import datetime
from utils.logger import logger
from utils.file_manager import file_manager
from config.settings import settings
from models.memory import memory_manager


class EmergencyAI:
    """Emergency AI that works without internet"""

    def __init__(self):
        self.is_active = False
        self.emergency_mode = False
        self.power_mode = "normal"  # normal, low, emergency
        self.offline_responses = self._load_offline_responses()
        self.survival_guides = self._load_survival_guides()
        self.emergency_contacts = self._load_emergency_contacts()

    def _load_offline_responses(self) -> Dict[str, List[str]]:
        """Load pre-defined offline responses"""
        return {
            "greeting": [
                "Sir, main Emergency AI hoon. Internet bina bhi kaam kar raha hun.",
                "Namaste Sir, Jarvis Emergency mode me hai. Offline mode active."
            ],
            "help": [
                "Sir, main offline mode me hoon. Main aapki madad kar sakta hun bina internet ke.",
                "Emergency mode active. Koi bhi jankari chahiye to bataiye."
            ],
            "unknown": [
                "Sir, mujhe ye pakka nahi pata. Main offline hun, koi galat jankari nahi dena chahunga.",
                "Main iske bare mein offline pakka nahi bata sakta. Safe wala option batata hun."
            ],
            "survival": [
                "Sir, survival guide available hai. Kahan tak pahuche aapko?",
                "Emergency survival mode. Main aapko surakshit rakhne ki koshish karunga."
            ],
            "battery_low": [
                "Sir, battery kam hai. Main low power mode pe switch kar raha hun.",
                "Battery low hai. Sirf zaroori features chalu rakh raha hun."
            ],
            "power_outage": [
                "Sir, bijli chali gayi hai. Main battery pe chal raha hun.",
                "Power outage detected. Emergency mode active."
            ]
        }

    def _load_survival_guides(self) -> Dict[str, Any]:
        """Load survival guides from guides.json"""
        try:
            guides_file = os.path.join(os.path.dirname(__file__), "..", "guides.json")
            if os.path.exists(guides_file):
                with open(guides_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # Real guard-file format: {"seal": ..., "guides": [{title, verified, options}, ...]}
                guides = data.get("guides")
                if isinstance(guides, list):
                    result = {}
                    for entry in guides:
                        if isinstance(entry, dict) and entry.get("title"):
                            result[entry["title"].lower()] = entry
                    return result
                # Legacy fallback: knowledge_base.survival_guides
                return data.get("knowledge_base", {}).get("survival_guides", {})
        except Exception as e:
            logger.error(f"Failed to load survival guides: {e}", feature="emergency_ai")
        return {}

    def _load_emergency_contacts(self) -> Dict[str, Any]:
        """Load emergency contacts"""
        try:
            guides_file = os.path.join(os.path.dirname(__file__), "..", "guides.json")
            if os.path.exists(guides_file):
                with open(guides_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get("emergency_contacts", {})
        except Exception as e:
            logger.error(f"Failed to load emergency contacts: {e}", feature="emergency_ai")
        return {}

    def activate_emergency_mode(self) -> bool:
        """Activate emergency AI mode"""
        try:
            self.is_active = True
            self.emergency_mode = True
            self.power_mode = "emergency"
            logger.info("Emergency AI mode activated", feature="emergency_ai")
            memory_manager.add_entry("Emergency AI mode activated", type="emergency")
            return True
        except Exception as e:
            logger.error(f"Failed to activate emergency mode: {e}", feature="emergency_ai")
            return False

    def deactivate_emergency_mode(self) -> bool:
        """Deactivate emergency AI mode"""
        try:
            self.is_active = False
            self.emergency_mode = False
            self.power_mode = "normal"
            logger.info("Emergency AI mode deactivated", feature="emergency_ai")
            return True
        except Exception as e:
            logger.error(f"Failed to deactivate emergency mode: {e}", feature="emergency_ai")
            return False

    def get_response(self, query: str) -> str:
        """Get response for query in emergency/offline mode"""
        try:
            query_lower = query.lower()

            # Check for emergency keywords
            if any(word in query_lower for word in ["emergency", "madad", "bachao", "help", "survive"]):
                return random.choice(self.offline_responses["survival"])

            # Check for greeting
            if any(word in query_lower for word in ["hello", "hi", "namaste", "jarvis", "start"]):
                return random.choice(self.offline_responses["greeting"])

            # Check for battery/power
            if any(word in query_lower for word in ["battery", "bijli", "power", "charge"]):
                return random.choice(self.offline_responses["battery_low"])

            # Check for general help
            if any(word in query_lower for word in ["help", "kya kar sakta", "features", "kaam"]):
                return random.choice(self.offline_responses["help"])

            # Default response - honest that we don't know
            return random.choice(self.offline_responses["unknown"])
        except Exception as e:
            logger.error(f"Failed to get emergency response: {e}", feature="emergency_ai")
            return "Sir, main offline hun. Koi problem ho to batayiye."

    def get_survival_guide(self, topic: str = None) -> Dict[str, Any]:
        """Get survival guide for a specific topic"""
        try:
            if topic and topic in self.survival_guides:
                return self.survival_guides[topic]

            # Return all survival guides
            return self.survival_guides
        except Exception as e:
            logger.error(f"Failed to get survival guide: {e}", feature="emergency_ai")
            return {}

    def get_emergency_contacts(self, country: str = "india") -> Dict[str, Any]:
        """Get emergency contacts for a country"""
        try:
            country_lower = country.lower()
            if country_lower in self.emergency_contacts:
                return self.emergency_contacts[country_lower]
            return self.emergency_contacts.get("india", {})
        except Exception as e:
            logger.error(f"Failed to get emergency contacts: {e}", feature="emergency_ai")
            return {}

    def is_internet_available(self) -> bool:
        """Check if internet is available (simulated)"""
        # In real implementation, this would check network connectivity
        return settings.get("internet", False)

    def switch_to_offline_mode(self) -> bool:
        """Switch to offline mode"""
        try:
            self.is_active = True
            self.emergency_mode = True
            logger.info("Switched to offline mode", feature="emergency_ai")
            return True
        except Exception as e:
            logger.error(f"Failed to switch to offline mode: {e}", feature="emergency_ai")
            return False

    def get_power_mode(self) -> str:
        """Get current power mode"""
        return self.power_mode

    def set_power_mode(self, mode: str) -> bool:
        """Set power mode"""
        try:
            valid_modes = ["normal", "low", "emergency"]
            if mode not in valid_modes:
                logger.error(f"Invalid power mode: {mode}", feature="emergency_ai")
                return False

            self.power_mode = mode
            logger.info(f"Power mode set to: {mode}", feature="emergency_ai")
            return True
        except Exception as e:
            logger.error(f"Failed to set power mode: {e}", feature="emergency_ai")
            return False

    def get_emergency_status(self) -> Dict[str, Any]:
        """Get emergency AI status"""
        return {
            "is_active": self.is_active,
            "emergency_mode": self.emergency_mode,
            "power_mode": self.power_mode,
            "offline": not self.is_internet_available(),
            "survival_guides_available": len(self.survival_guides) > 0,
            "emergency_contacts_available": len(self.emergency_contacts) > 0
        }


# Global emergency AI instance
emergency_ai = EmergencyAI()