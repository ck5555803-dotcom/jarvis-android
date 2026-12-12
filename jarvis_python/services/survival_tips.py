"""
Survival Tips Mixin
Situation tips aur panic instructions (survival.py se split).
"""

from typing import List
from utils.logger import logger


class SurvivalTipsMixin:
    """Tips/instructions methods SurvivalGuide ke liye."""

    def get_survival_tips(self, situation: str = None) -> List[str]:
        """Get survival tips for a situation"""
        try:
            if situation == "earthquake":
                tips = [
                    "Drop, Cover, and Hold On",
                    "Stay under sturdy table or desk",
                    "Stay away from windows, mirrors, glass",
                    "Do not run outside during shaking",
                    "After shaking stops, move to open area"
                ]
            elif situation == "flood":
                tips = [
                    "Move to higher ground immediately",
                    "Do not walk through moving water (6 inches can knock you down)",
                    "Turn off electricity at main switch",
                    "Take emergency kit with important documents",
                    "Do not drive through flooded roads"
                ]
            elif situation == "fire":
                tips = [
                    "Stop, Drop, Roll if clothes catch fire",
                    "Crawl low under smoke",
                    "Feel doors with back of hand before opening",
                    "Use stairs, never elevators",
                    "Call fire department from outside"
                ]
            elif situation == "medical":
                tips = [
                    "Call emergency services (112 in India)",
                    "Check if person is breathing",
                    "Apply pressure to stop bleeding",
                    "Do not move injured person unless in danger",
                    "Stay with person until help arrives"
                ]
            else:
                tips = [
                    "Shanti rakhein aur soch-samajh ke faisla lein",
                    "Paani aur khane ka zameer rakhein",
                    "Emergency contacts ki list taiyar rakhein",
                    "First aid kit hamesha saath rakhein",
                    "Safest jagah pe jaye aur wahin rahein"
                ]
            return tips
        except Exception as e:
            logger.error(f"Failed to get survival tips: {e}", feature="survival_guide")
            return []

    def get_panic_instructions(self) -> List[str]:
        """Get panic mode instructions"""
        return [
            "1. Shanti rakhein. Ghabraayein nahi.",
            "2. Deep saans lein - 4 second saans andar, 4 second bahar.",
            "3. Emergency number 112 pe call karein.",
            "4. Agar kisi ki jaan khatre mein hai, to turant madad bulayein.",
            "5. Survival guide mein relevant topic dhayein.",
            "6. Apne padosiyon ko bhi alert karein agar surakshit ho.",
            "7. Jab tak madad na pahunch jaye, surakshit jagah pe rahein."
        ]
