#!/usr/bin/env python3
"""Turn-by-Turn Navigation - Offline routing with voice instructions"""
import logging
import math
from typing import List, Tuple, Optional, Callable

logger = logging.getLogger(__name__)


class TurnByTurnNavigator:
    """Offline turn-by-turn navigation with voice instructions"""
    
    def __init__(self, tts_engine=None):
        self.tts_engine = tts_engine
        self.route = []
        self.current_step = 0
        self.is_navigating = False
        self._on_arrival = None
        
    def set_route(self, waypoints: List[Tuple[float, float]]):
        """Set route waypoints (lat, lon pairs)"""
        self.route = waypoints
        self.current_step = 0
        logger.info(f"Route set with {len(waypoints)} waypoints")
    
    def start_navigation(self):
        """Start navigation"""
        if not self.route:
            logger.warning("No route set")
            return False
        self.is_navigating = True
        self.current_step = 0
        self._announce_step()
        logger.info("Navigation started")
        return True
    
    def stop_navigation(self):
        """Stop navigation"""
        self.is_navigating = False
        logger.info("Navigation stopped")
    
    def update_location(self, lat: float, lon: float):
        """Update current location and check for turn"""
        if not self.is_navigating or not self.route:
            return
        
        if self.current_step >= len(self.route) - 1:
            self._announce_arrival()
            self.is_navigating = False
            return
        
        # Check distance to next waypoint
        next_wp = self.route[self.current_step + 1]
        distance = self._haversine(lat, lon, next_wp[0], next_wp[1])
        
        if distance < 50:  # Within 50 meters
            self.current_step += 1
            self._announce_step()
    
    def _announce_step(self):
        """Announce current navigation step"""
        if self.current_step >= len(self.route):
            return
        
        if self.current_step < len(self.route) - 1:
            next_wp = self.route[self.current_step + 1]
            current = self.route[self.current_step]
            bearing = self._calculate_bearing(current[0], current[1], next_wp[0], next_wp[1])
            direction = self._bearing_to_direction(bearing)
            
            # Calculate distance
            dist = self._haversine(current[0], current[1], next_wp[0], next_wp[1])
            dist_text = f"{int(dist)} meters" if dist < 1000 else f"{dist/1000:.1f} km"
            
            instruction = f"{direction} mudna hai, {dist_text} aage"
            if self.tts_engine:
                self.tts_engine.speak(instruction)
            logger.info(f"Navigation: {instruction}")
    
    def _announce_arrival(self):
        """Announce arrival"""
        msg = "Aap pahunch gaye hain. Destination reached."
        if self.tts_engine:
            self.tts_engine.speak(msg)
        if self._on_arrival:
            self._on_arrival()
    
    def _haversine(self, lat1, lon1, lat2, lon2) -> float:
        """Calculate distance in meters between two GPS points"""
        R = 6371000  # Earth radius in meters
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlmb = math.radians(lon2 - lon1)
        a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlmb/2)**2
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    def _calculate_bearing(self, lat1, lon1, lat2, lon2) -> float:
        """Calculate bearing between two points"""
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dlmb = math.radians(lon2 - lon1)
        x = math.sin(dlmb) * math.cos(phi2)
        y = math.cos(phi1)*math.sin(phi2) - math.sin(phi1)*math.cos(phi2)*math.cos(dlmb)
        return (math.degrees(math.atan2(x, y)) + 360) % 360
    
    def _bearing_to_direction(self, bearing: float) -> str:
        """Convert bearing to Hindi direction"""
        if bearing < 22.5 or bearing >= 337.5:
            return "Seedha"
        elif bearing < 67.5:
            return "Daaye (northeast)"
        elif bearing < 112.5:
            return "Daaye"
        elif bearing < 157.5:
            return "Daaye (southeast)"
        elif bearing < 202.5:
            return "Ulta (south)"
        elif bearing < 247.5:
            return "Baaye (southwest)"
        elif bearing < 292.5:
            return "Baaye"
        else:
            return "Baaye (northwest)"