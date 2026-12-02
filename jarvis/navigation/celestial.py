#!/usr/bin/env python3
"""Celestial Navigation - Star/sun navigation without GPS"""
import logging
import math
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)


class CelestialNavigation:
    """GPS-free navigation using sun, stars, and shadow stick"""
    
    def __init__(self):
        pass
    
    def sun_position_method(self) -> Dict:
        """Navigate using sun position (analog watch method)"""
        return {
            'method': 'Sun Position (Analog Watch)',
            'steps': [
                'Hold watch horizontally with 12 o\'clock pointing to the sun',
                'Bisect angle between hour hand and 12 o\'clock',
                'That line points South (Northern Hemisphere)',
                'In Southern Hemisphere: 12 points to sun, bisect points North',
                'Note: Adjust for daylight saving time',
                'Morning: sun in East, Evening: sun in West'
            ],
            'accuracy': 'Approximate - good for general direction',
            'best_time': 'Clear sky, daytime'
        }
    
    def shadow_stick_method(self) -> Dict:
        """Navigate using shadow stick"""
        return {
            'method': 'Shadow Stick',
            'steps': [
                'Place a straight stick vertically in ground',
                'Mark shadow tip with a stone (point A)',
                'Wait 15-30 minutes',
                'Mark new shadow tip (point B)',
                'Draw line from A to B - this is East-West line',
                'A is West, B is East (in Northern Hemisphere)',
                'Perpendicular to this line is North-South',
                'North is the shorter shadow direction'
            ],
            'accuracy': 'Good - works anywhere with sun',
            'best_time': 'Sunny day, 15-30 min wait'
        }
    
    def star_navigation(self) -> Dict:
        """Navigate using stars (Pole Star, Orion)"""
        return {
            'method': 'Star Navigation',
            'steps': [
                'Find North Star (Polaris):',
                '  - Locate Big Dipper (Saptarishi)',
                '  - Follow the two pointer stars (end of bowl)',
                '  - Extend 5x the distance - that\'s Polaris',
                '  - Polaris points North (Northern Hemisphere)',
                'Find South (Southern Hemisphere):',
                '  - Locate Southern Cross (Crux)',
                '  - Extend the long axis 4.5x',
                '  - That points to South Celestial Pole',
                'Orion method:',
                '  - Orion\'s belt rises in East, sets in West',
                '  - Middle star of belt points South (roughly)',
                'Cassiopeia: Opposite Big Dipper, also points to Polaris'
            ],
            'accuracy': 'Good at night, clear sky',
            'best_time': 'Night, clear sky, no light pollution'
        }
    
    def get_all_methods(self) -> List[Dict]:
        return [
            self.sun_position_method(),
            self.shadow_stick_method(),
            self.star_navigation()
        ]
    
    def get_direction_from_sun(self, time_hour: int, is_northern: bool = True) -> str:
        """Estimate direction based on time and sun position"""
        if 6 <= time_hour < 12:
            return "Sun in East - facing sun, left is North"
        elif 12 <= time_hour < 18:
            return "Sun in West - facing sun, right is North"
        else:
            return "Sun not visible - use stars or other methods"
    
    def get_emergency_navigation_tips(self) -> List[str]:
        return [
            "Always carry a compass as backup",
            "Note landmarks and direction of travel",
            "Mark trail with stones/branches",
            "Follow water downstream (usually leads to civilization)",
            "Walk during day, rest at night",
            "Stay on ridges for better visibility",
            "Avoid walking in circles - pick a landmark and walk toward it",
            "If lost, stay put and signal for help"
        ]