#!/usr/bin/env python3
"""Medical First Aid - Structured first aid from guides"""
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class MedicalFirstAid:
    """Medical first aid information from guides"""
    
    MEDICAL_TOPICS = [
        'Paani', 'Bukhar', 'Pet', 'Chot', 'Saanp', 'Kutta',
        'Behosh', 'Aankh', 'Kaan', 'Naak', 'Haddi', 'Moch',
        'Dard', 'Zehar', 'Garmi', 'Thand'
    ]
    
    HELPLINES = {
        'emergency': '112',
        'poison': '1800-116-117 (AIIMS Poison Centre)',
        'ambulance': '108 / 102',
        'women': '181',
        'child': '1098',
    }
    
    def __init__(self, guide_loader):
        self.guide_loader = guide_loader
        
    def get_first_aid(self, topic: str) -> Optional[Dict]:
        """Get first aid info for a topic"""
        guide = self.guide_loader.get_guide(topic) if self.guide_loader else None
        if not guide:
            return None
        return {
            'title': guide.get('title', topic),
            'verified': guide.get('verified', False),
            'steps': guide.get('options', []),
            'sources': guide.get('sources', []),
            'helplines': self.HELPLINES
        }
    
    def get_all_medical_topics(self) -> List[str]:
        return self.MEDICAL_TOPICS
    
    def is_medical_query(self, query: str) -> bool:
        """Check if query is medical in nature"""
        medical_keywords = [
            'bukhar', 'fever', 'dawai', 'medicine', 'pet', 'ulti', 'dast',
            'chot', 'khoon', 'saanp', 'kutta', 'behosh', 'haddi', 'moch',
            'zehar', 'poison', 'aankh', 'kaan', 'naak', 'garmi', 'thand',
            'sardi', 'dard', 'sujan', 'fracture', 'burn', 'bite', 'sting'
        ]
        query_lower = query.lower()
        return any(kw in query_lower for kw in medical_keywords)
    
    def get_emergency_response(self, query: str) -> str:
        """Get emergency first-aid response with helpline"""
        topic = None
        for t in self.MEDICAL_TOPICS:
            if t.lower() in query.lower():
                topic = t
                break
        
        if topic:
            info = self.get_first_aid(topic)
            if info:
                steps = "\n".join(f"{i+1}. {s}" for i, s in enumerate(info['steps'][:3]))
                return f"{info['title']}:\n{steps}\n\nSources: {', '.join(info['sources'])}\nHelpline: {self.HELPLINES['emergency']}"
        
        return (f"Pakka nahi - medical query detected.\n"
                f"Emergency: {self.HELPLINES['emergency']}\n"
                f"Poison: {self.HELPLINES['poison']}\n"
                f"Ambulance: {self.HELPLINES['ambulance']}")