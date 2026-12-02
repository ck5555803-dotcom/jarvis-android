#!/usr/bin/env python3
"""Shelter & Jugaad Module - Improvised shelter and survival tricks"""
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class ShelterJugaadModule:
    """Shelter, tent, and jugaad (improvised) survival techniques"""
    
    SHELTER_TYPES = {
        'lean_to': {
            'name': 'Lean-To Shelter',
            'materials': ['Branches', 'Leaves', 'Rope/Twine', 'Tarp (optional)'],
            'steps': [
                'Find a sturdy horizontal branch (ridgepole) between two trees',
                'Lean smaller branches against the ridgepole at 45-degree angle',
                'Cover with leaves, grass, or bark for insulation',
                'Build a fire reflector wall on the open side',
                'Ensure drainage - slightly elevated ground'
            ],
            'best_for': 'Quick shelter, mild weather'
        },
        'debris_hut': {
            'name': 'Debris Hut',
            'materials': ['Long branches', 'Leaves/Debris', 'Insulation material'],
            'steps': [
                'Create a tripod or A-frame with long branches',
                'Add ribbing (smaller branches) along the frame',
                'Pile leaves, grass, moss 2-3 feet thick for insulation',
                'Create a small entrance (keep heat in)',
                'Line interior with dry material for warmth'
            ],
            'best_for': 'Cold weather survival'
        },
        'tarp_shelter': {
            'name': 'Tarp Shelter',
            'materials': ['Tarp', 'Rope', 'Stakes', 'Trees/Posts'],
            'steps': [
                'Tie a rope between two trees at chest height',
                'Drape tarp over rope (A-frame style)',
                'Stake down corners and sides',
                'Adjust for wind direction',
                'Create a ground cover with second tarp if available'
            ],
            'best_for': 'Rain protection, quick setup'
        },
        'snow_cave': {
            'name': 'Snow Cave',
            'materials': ['Snow', 'Shovel/Digging tool'],
            'steps': [
                'Find a snow drift at least 6 feet deep',
                'Dig entrance tunnel upward into the drift',
                'Hollow out sleeping area above entrance level',
                'Create ventilation hole in roof',
                'Smooth walls to prevent dripping',
                'Place insulation (pine branches) on floor'
            ],
            'best_for': 'Winter survival, blizzard conditions'
        }
    }
    
    WATER_FILTRATION = [
        'Cloth filter: Strain through clean cloth 2-3 times',
        'Sand filter: Layer sand, charcoal, gravel in container',
        'Boiling: Boil 1 minute (3 min at high altitude)',
        'SODIS: Clear bottle in direct sunlight 6 hours',
        'Chemical: Chlorine/iodine tablets (follow instructions)',
    ]
    
    FIRE_METHODS = [
        'Friction (bow drill, hand drill)',
        'Flint and steel',
        'Magnifying glass (sunny day)',
        'Battery + steel wool',
        'Chemical (potassium permanganate + glycerin)',
    ]
    
    def __init__(self, guide_loader=None):
        self.guide_loader = guide_loader
    
    def get_shelter_types(self) -> List[str]:
        return list(self.SHELTER_TYPES.keys())
    
    def get_shelter_info(self, shelter_type: str) -> Dict:
        return self.SHELTER_TYPES.get(shelter_type, {})
    
    def get_water_filtration(self) -> List[str]:
        return self.WATER_FILTRATION
    
    def get_fire_methods(self) -> List[str]:
        return self.FIRE_METHODS
    
    def get_jugaad_tips(self) -> List[str]:
        return [
            'Use plastic bottles as water containers and filters',
            'Use aluminum foil as signal mirror and cooking surface',
            'Use shoelaces as cordage for shelter building',
            'Use trash bags as rain poncho or water collector',
            'Use soda can as stove (with alcohol fuel)',
            'Use watch as compass (hour hand points to sun, bisect with 12)',
            'Use plastic bag as solar still for water collection',
            'Use duct tape for repairs, splints, waterproofing',
            'Use paracord for shelter, snares, fishing line',
            'Use bandana as filter, sling, tourniquet, signal flag'
        ]