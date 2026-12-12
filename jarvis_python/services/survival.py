"""
Survival Guide & Panic Mode Module
Survival tips and emergency panic mode
Part of feature: Survival Guide Aur Ghabrahat Mode (feature 32)
Data: services/survival_data.py | Tips: services/survival_tips.py
"""

from copy import deepcopy
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from services.survival_data import SURVIVAL_GUIDES, EMERGENCY_CONTACTS
from services.survival_tips import SurvivalTipsMixin


class SurvivalGuide(SurvivalTipsMixin):
    """Manages survival guide and panic mode"""

    def __init__(self):
        self.panic_mode_active = False
        self.survival_guides = self._load_survival_guides()
        self.emergency_contacts = self._load_emergency_contacts()
        self.panic_contacts = []
        self.panic_triggered_time = None

    def _load_survival_guides(self) -> Dict[str, Any]:
        """Load survival guides"""
        return deepcopy(SURVIVAL_GUIDES)

    def _load_emergency_contacts(self) -> Dict[str, Any]:
        """Load emergency contacts"""
        return deepcopy(EMERGENCY_CONTACTS)

    def activate_panic_mode(self) -> Dict[str, Any]:
        """Activate panic mode - emergency assistance"""
        try:
            self.panic_mode_active = True
            self.panic_triggered_time = datetime.now().isoformat()

            logger.warning("PANIC MODE ACTIVATED", feature="survival_guide")

            return {
                "success": True,
                "message": "Panic mode activated. Emergency contacts and survival guide available.",
                "activated_at": self.panic_triggered_time,
                "emergency_contacts": self.emergency_contacts.get("india", {}),
                "survival_guides": list(self.survival_guides.keys()),
                "instructions": [
                    "Shanti rakhein. Deep saans lein.",
                    "Emergency contacts ke paas call karein.",
                    "Survival guide mein jaye aur instructions follow karein.",
                    "Agar kisi ki jaan khatre mein hai, to Aapad Dharma lagu hoga."
                ]
            }
        except Exception as e:
            logger.error(f"Failed to activate panic mode: {e}", feature="survival_guide")
            return {"success": False, "error": str(e)}

    def deactivate_panic_mode(self) -> bool:
        """Deactivate panic mode"""
        try:
            self.panic_mode_active = False
            self.panic_triggered_time = None
            logger.info("Panic mode deactivated", feature="survival_guide")
            return True
        except Exception as e:
            logger.error(f"Failed to deactivate panic mode: {e}", feature="survival_guide")
            return False

    def is_panic_mode_active(self) -> bool:
        """Check if panic mode is active"""
        return self.panic_mode_active

    def get_survival_guide(self, category: str = None) -> Dict[str, Any]:
        """Get survival guide content"""
        try:
            if category and category in self.survival_guides:
                return self.survival_guides[category]
            return self.survival_guides
        except Exception as e:
            logger.error(f"Failed to get survival guide: {e}", feature="survival_guide")
            return {}

    def get_guide_by_topic(self, topic: str) -> Optional[Dict[str, Any]]:
        """Get specific survival guide topic"""
        try:
            for category, data in self.survival_guides.items():
                for section in data.get('sections', []):
                    if section.get('topic', '').lower() == topic.lower():
                        return section
            return None
        except Exception as e:
            logger.error(f"Failed to get guide topic: {e}", feature="survival_guide")
            return None

    def get_emergency_contacts(self, country: str = "india") -> Dict[str, Any]:
        """Get emergency contacts"""
        country_lower = country.lower()
        if country_lower in self.emergency_contacts:
            return self.emergency_contacts[country_lower]
        return self.emergency_contacts.get("india", {})

    def add_panic_contact(self, name: str, phone: str, relationship: str = "") -> bool:
        """Add emergency contact for panic mode"""
        try:
            self.panic_contacts.append({
                "name": name,
                "phone": phone,
                "relationship": relationship,
                "added_at": datetime.now().isoformat()
            })
            logger.info(f"Panic contact added: {name}", feature="survival_guide")
            return True
        except Exception as e:
            logger.error(f"Failed to add panic contact: {e}", feature="survival_guide")
            return False

    def get_panic_contacts(self) -> List[Dict[str, Any]]:
        """Get panic contacts"""
        return self.panic_contacts

    def get_status(self) -> Dict[str, Any]:
        """Get survival guide status"""
        return {
            "panic_mode_active": self.panic_mode_active,
            "panic_triggered_at": self.panic_triggered_time,
            "survival_categories": list(self.survival_guides.keys()),
            "emergency_contacts_count": len(self.emergency_contacts.get("india", {})),
            "panic_contacts_count": len(self.panic_contacts),
            "available_guides": list(self.survival_guides.keys())
        }


# Global survival guide instance
survival_guide = SurvivalGuide()
