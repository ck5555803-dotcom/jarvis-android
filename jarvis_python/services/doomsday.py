"""
Doomsday & Emergency Preparedness Module
Long-term emergency preparedness and doomsday readiness
Feature: Doomsday Preparedness
"""

from typing import Dict, Any, List, Optional
from utils.logger import logger
from services.guide_manager import GuideManager


class DoomsdayPreparedness:
    """Doomsday and long-term emergency preparedness guidelines."""

    DOOMSDAY_CATEGORIES = {
        "supplies": {
            "title": "Emergency Supplies",
            "essentials": [
                "Water: 4 liters per person per day for minimum 3 days",
                "Food: Non-perishable items, canned goods, dried fruits",
                "Medications: First aid kit, prescription medicines",
                "Power: Solar chargers, batteries, hand-crank radio",
                "Documents: Digital and printed copies of IDs, insurance",
                "Tools: Multi-tool, knife, rope, tape",
                "Communication: Whistle, mirror for signaling"
            ],
            "storage_tips": [
                "Rotate supplies every 6 months",
                "Keep cool, dry storage location",
                "Use airtight containers for food",
                "Keep cash in small denominations"
            ]
        },
        "communication": {
            "title": "Communication Plan",
            "essentials": [
                "Family meeting points (near and far)",
                "Out-of-area contact person",
                "Important phone numbers written down",
                "Emergency service numbers saved and written",
                "Walkie-talkies or satellite phone if available"
            ]
        },
        "evacuation": {
            "title": "Evacuation Preparedness",
            "essentials": [
                "Keep car fuel tank at least half full",
                "Pack bug-out bag with 72 hours of supplies",
                "Know multiple evacuation routes",
                "Identify safe shelters along routes",
                "Keep emergency kit by exit door"
            ]
        },
        "mental_health": {
            "title": "Mental Health & Morale",
            "essentials": [
                "Maintain routine as much as possible",
                "Keep family together",
                "Share information honestly with children",
                "Practice deep breathing and meditation",
                "Keep games, books, or other diversions"
            ]
        }
    }

    def get_doomsday_guide(self, category: str = None) -> Optional[Dict[str, Any]]:
        """Get doomsday guide by category."""
        try:
            if category and category in self.DOOMSDAY_CATEGORIES:
                return self.DOOMSDAY_CATEGORIES[category]
            return None
        except Exception as e:
            logger.error(f"Failed to get doomsday guide: {e}", feature="doomsday")
            return None

    def get_all_categories(self) -> List[str]:
        """Get all available doomsday categories."""
        return list(self.DOOMSDAY_CATEGORIES.keys())

    def get_preparedness_checklist(self) -> List[str]:
        """Get general preparedness checklist."""
        return [
            "Week 1: Emergency contacts list, 72-hour bug-out bag",
            "Month 1: Extra water storage, non-perishable food (2 weeks supply)",
            "Month 3: First aid kit, medications, important documents copied",
            "Month 6: Alternative power sources, tools, comprehensive supplies",
            "Year 1: Full emergency preparedness plan, regular practice drills"
        ]