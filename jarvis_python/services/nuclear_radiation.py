"""
Nuclear Radiation Survival Module
Nuclear radiation emergency tips and protection
Feature: Nuclear Radiation Survival (part of survival guide)
"""

from typing import Dict, Any, List, Optional
from utils.logger import logger
from services.guide_manager import GuideManager


class NuclearRadiation:
    """Nuclear radiation survival and protection guidelines."""

    RADIATION_TOPICS = {
        "protection": {
            "title": "Radiation Protection",
            "content": [
                "Radition lag jaye to bina doctor ke turant kya karo:",
                "Geeli / thandi jagah se hatake sukhi garam jagah me le jao",
                "Kapde dheele karo, poori body cover karein",
                "Gardan / kakhi par thanda geela kapda rakho",
                "Direct aag / heater ke paas mat bithao",
                "Behos ho to paani mat pilao, karvat me letayo"
            ]
        },
        "symptoms": {
            "title": "Radiation Exposure Symptoms",
            "content": [
                "Behoshi jaisa lagna, kanpna, chakkar",
                "Sir dard aur aankh dhundhlana",
                "Chamdi sukki ya garmi lagna",
                "Behosh hone ki ahimsa, ulti aur dast",
                "3 se 4 din seedha bukhar na utarna"
            ]
        },
        "decontamination": {
            "title": "Decontamination",
            "content": [
                "Kapde utarte waqt seedha na dekho, poora body cover karo",
                "Haath-paar saaf paani se dhoyein",
                "Aankh mein gaya ho to 15-20 minute tak behte paani se dhoyein",
                "Skin par gaya ho to kapde utar ke 15-20 minute paani se dhoyein",
                "Behosh ho to koi cheez mat pilao",
                "Turant hospital le jao, doctor ko poori batayein kya hua"
            ]
        },
        "first_aid": {
            "title": "First Aid for Radiation",
            "content": [
                "Thanda geela kapda pack kar ke lagao afeqt part par",
                "Badi haddon par boro kapda use karo",
                "Diet mein calcium aur iron wali cheezein lein (doctor ki salah)",
                "Paani pilate rahein (saaf paani sirf)",
                "Behos ho to seedha letao, pair thode upar rakho"
            ]
        }
    }

    def get_radiation_guide(self, topic: str = None) -> Optional[Dict[str, Any]]:
        """Get radiation survival guide by topic."""
        try:
            if topic and topic in self.RADIATION_TOPICS:
                return self.RADIATION_TOPICS[topic]
            return None
        except Exception as e:
            logger.error(f"Failed to get radiation guide: {e}", feature="nuclear_radiation")
            return None

    def get_all_topics(self) -> List[str]:
        """Get all available radiation topics."""
        return list(self.RADIATION_TOPICS.keys())

    def get_safety_tips(self) -> List[str]:
        """Get general radiation safety tips."""
        return [
            "Radiation alert sune turant ghar jao ya safe jagah le jao",
            "Khidki-darwaze band rakho, bijli ke switch off karo",
            "Gas cylinder aur mombatti jalaana mat",
            "Teen baar seeti lagawao awaaz se janwar door rehte hain",
            "Paani piye to sirf saaf, ubali hui bottle wali",
            "Bina fridge ke paani thanda rakho matke ya ghade me",
            "Dhoop me 6 ghanto tak bottle rakh kar SODIS kar sakte ho"
        ]