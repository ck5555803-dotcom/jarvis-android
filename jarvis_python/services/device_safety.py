"""
Device Safety & Security Module
Device safety, children safety, and security features
Feature: Device Safety & Aapad Dharma
"""

from typing import Dict, Any, List, Optional
from utils.logger import logger
from services.guide_manager import GuideManager


class DeviceSafety:
    """Device safety, child safety, and security guidelines."""

    DEVICE_TOPICS = {
        "children_safety": {
            "title": "Child Safety",
            "content": [
                "Bachon ko pakaana sikhayein - khana khilane se pehle haath dhoyein",
                "Anjaan khana/pani dene se mat karo",
                "Bachon ko jagaah par chhod kar mat jao",
                "Raat ko akele jungle/pahad me mat jao",
                "Saanjh akele ghar me mat rakho",
                "Kutta/jungle janwar se bacho - turant hospital le jao"
            ]
        },
        "general_safety": {
            "title": "General Safety",
            "content": [
                "Ghabrao mat, dhiyan rahein",
                "Khuli hawa me lein",
                "Paani pilate rahein (saaf paani)",
                "Basi khana mat khao",
                "Daktar ko dikhaye bina dawai mat khao",
                "Hospital le jao agar condition badhne lage"
            ]
        },
        "device_security": {
            "title": "Device Security",
            "content": [
                "Phone lock enable karein (PIN/fingerprint)",
                "Important data backup lein",
                "Anjaan links par mat jayein",
                "Aapad situation mein 112 call karein",
                "Battery save rakhein emergency ke liye",
                "Personal information sharing mat karein"
            ]
        },
        "elderly_care": {
            "title": "Elderly Care",
            "content": [
                "Dawai ka time table rakhein",
                "Regular health checkups",
                "Emergency contacts easily accessible",
                "Fall prevention measures",
                "Proper nutrition and hydration",
                "Emotional support and regular visits"
            ]
        }
    }

    def get_device_guide(self, topic: str = None) -> Optional[Dict[str, Any]]:
        """Get device safety guide by topic."""
        try:
            if topic and topic in self.DEVICE_TOPICS:
                return self.DEVICE_TOPICS[topic]
            return None
        except Exception as e:
            logger.error(f"Failed to get device safety guide: {e}", feature="device_safety")
            return None

    def get_all_topics(self) -> List[str]:
        """Get all available device safety topics."""
        return list(self.DEVICE_TOPICS.keys())

    def get_emergency_prep_tips(self) -> List[str]:
        """Get emergency preparation tips."""
        return [
            "1. Emergency numbers (112, 100, 101, 102, 108, 1091, 1098) save karein",
            "2. Family members ke numbers har ghar member ke paas hon",
            "3. First aid kit ghar mein hona chahiye",
            "4. Paani aur khana storage ki planning karein",
            "5. Radio ya battery backup rahein",
            "6. Family meeting point finalize karein",
            "7. Baar-baar practice karein disaster drill"
        ]