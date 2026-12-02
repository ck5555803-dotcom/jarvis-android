#!/usr/bin/env python3
"""Nuclear & Radiation Module - Radiation safety info"""
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class NuclearRadiationModule:
    """Nuclear and radiation safety information"""
    
    RADIATION_TOPICS = {
        'radiation_basics': {
            'title': 'Radiation Basics',
            'info': 'Radiation is energy traveling through space. Types: Alpha, Beta, Gamma, Neutron.',
            'safety': 'Distance, Time, Shielding - reduce exposure by increasing distance, reducing time, using shielding.',
            'sources': ['IAEA', 'WHO', 'NDMA']
        },
        'potassium_iodide': {
            'title': 'Potassium Iodide (KI)',
            'info': 'KI blocks radioactive iodine absorption by thyroid. Only take when instructed by authorities.',
            'dosage': 'NEVER self-medicate. Follow official instructions only.',
            'sources': ['WHO', 'IAEA', 'FDA']
        },
        'shelter': {
            'title': 'Radiation Shelter',
            'info': 'Stay indoors, seal windows/doors, turn off ventilation, move to basement/inner room.',
            'duration': 'Stay sheltered until authorities say safe (usually 24-48 hours).',
            'sources': ['NDMA', 'FEMA', 'Red Cross']
        },
        'decontamination': {
            'title': 'Decontamination',
            'info': 'Remove contaminated clothing, shower with soap and water, do not scrub skin.',
            'sources': ['CDC', 'WHO', 'Red Cross']
        }
    }
    
    def __init__(self, guide_loader=None):
        self.guide_loader = guide_loader
        
    def get_topic(self, topic: str) -> Dict:
        return self.RADIATION_TOPICS.get(topic, {})
    
    def get_all_topics(self) -> List[str]:
        return list(self.RADIATION_TOPICS.keys())
    
    def get_safety_checklist(self) -> List[str]:
        return [
            "Stay indoors and seal the building",
            "Turn off ventilation/AC",
            "Move to basement or inner room",
            "Listen to official radio/TV for instructions",
            "Do not go outside until authorities declare safe",
            "If exposed: remove clothes, shower, seek medical help",
            "Take KI only if instructed by authorities",
            "Keep emergency kit ready (water, food, radio, flashlight)"
        ]
    
    def get_device_safety_advisor(self) -> str:
        """Device safety: prevent electric shock/radiation exposure (Feature 48)"""
        return ("Device Safety Tips:\n"
                "1. Keep device away from water and moisture\n"
                "2. Use original charger only\n"
                "3. Avoid charging in extreme heat/cold\n"
                "4. Do not use damaged cables\n"
                "5. Keep device ventilated during heavy use\n"
                "6. If device gets hot, stop using and let it cool\n"
                "7. Avoid using device during thunderstorms\n"
                "8. Keep device dry - water + electricity = shock risk")