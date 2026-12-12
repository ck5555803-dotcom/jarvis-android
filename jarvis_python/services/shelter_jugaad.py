"""
Emergency Shelter & Jugaad Module
Emergency shelter construction and creative solutions (jugaad)
Feature: Emergency Shelter Survival
"""

from typing import Dict, Any, List, Optional
from utils.logger import logger
from services.guide_manager import GuideManager


class ShelterJugaad:
    """Emergency shelter construction and survival Jugaad."""

    SHELTER_TOPICS = {
        "basic_shelter": {
            "title": "Basic Emergency Shelter",
            "content": [
                "Pehle sookhi jagah dhoondhein jahan barish ka paani na jayein",
                "Mitticheedar mitti ya clay lein, usse paal banaen",
                "Pedon ke neeche ya khet ki mitti banaen temporary shelter",
                "Tin sheets ya plastic sheet lein aur unhe poles se band karen",
                "Shelter uchcha rakhein barish ke paani se",
                "Saanp / keedo se bachao ke liye neeche mat soyein"
            ]
        },
        "insulated_shelter": {
            "title": "Insulated Shelter (Cold Weather)",
            "content": [
                "Geeli chatai ya plastic sheet zameen par bिछao",
                "Do char patli charadon mein ek badi charadari lein",
                "Sir par topi ya gamchha dhariye",
                "Pairon me moze ya juta j신a",
                "Agarkambal na ho to newspaper bichwaen beech mein",
                "Agar bhari barish ho to uncha jagah shift karein"
            ]
        },
        "waterproof_shelter": {
            "title": "Waterproof Shelter (Rain)",
            "content": [
                "Paani se bachav ke liye plastic sheet poori tarah cover karein",
                "Charon taraf mitti daal ke plastic band karein",
                "Shelter ke neeche drain banaen barish ka paani bahar le jaye",
                "Shelter ke upar slightly uchha banaen barish ka paani jama na karein",
                "Jaga jahan water jama ho, wahan soyein nahi"
            ]
        },
        "fire_safety": {
            "title": "Fire Safety in Shelter",
            "content": [
                "Shelter mein aag na jale, lamp diya ya mombatti door rakho",
                "Agark fire ho to turant bahar nikalen",
                "Paani ka bharata bucket keep karein emergency ke liye",
                "Electric wire ya switch se door rahien",
                "Agilage ho to 'Stop, Drop, Roll' yaad rakho"
            ]
        }
    }

    def get_shelter_guide(self, topic: str = None) -> Optional[Dict[str, Any]]:
        """Get shelter guide by topic."""
        try:
            if topic and topic in self.SHELTER_TOPICS:
                return self.SHELTER_TOPICS[topic]
            return None
        except Exception as e:
            logger.error(f"Failed to get shelter guide: {e}", feature="shelter_jugaad")
            return None

    def get_all_topics(self) -> List[str]:
        """Get all available shelter topics."""
        return list(self.SHELTER_TOPICS.keys())

    def get_jugaad_tips(self) -> List[str]:
        """Get creative survival jugaad tips."""
        return [
            "Paani saaf karne ke liye: bottle me paani daal ke dhoop me 6 ghanto rakhen (SODIS method)",
            "Bina bijli ke thanda rahenge: matke ya ghade me geela kapda lapake chhaya me rakhen",
            "Bina fridge ke khana fresh rakhen: paani wali bottal par geela kapda lapake nichayein",
            "Jungle ya raaste bhool jaye to: suraj ko dhyaan rakhein, subah purab, shaam paschim",
            "Pedaal cycle ya gadi ka tyre puncure ho to: gaas fukaen, leafen use karein brake pad banane ke liye",
            "Kitna bhi kam ho, paani aur food ka hisaab rakhein rozana"
        ]