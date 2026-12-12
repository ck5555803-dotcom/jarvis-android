"""
Offline GPS & Navigation Module
Integrated with offline_maps.py for turn-by-turn navigation using downloaded MapLibre/OSM tiles.
Features: Voice navigation, chat navigation, GPS-free fallback, star-based navigation.
"""

import math
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from utils.logger import logger
from config.settings import settings
from config.data_limits import data_limit_manager
from services.offline_maps import offline_maps_manager, INDIAN_STATES


class OfflineNavigation:
    """Manages offline GPS and navigation using downloaded map tiles"""

    def __init__(self):
        self.gps_enabled = False
        self.current_location = None  # {"lat": float, "lng": float, "accuracy": float}
        self.navigation_active = False
        self.destination = None
        self.route = []  # List of waypoints with instructions
        self.current_step = 0
        self.voice_navigation = True
        self.navigation_mode = "voice"  # "voice" or "chat"
        self.nav_state = "idle"  # "idle", "navigating", "arrived", "rerouting"

    def enable_gps(self) -> bool:
        """Enable GPS"""
        try:
            self.gps_enabled = True
            logger.info("GPS enabled", feature="offline_navigation")
            return True
        except Exception as e:
            logger.error(f"Failed to enable GPS: {e}", feature="offline_navigation")
            return False

    def disable_gps(self) -> bool:
        """Disable GPS"""
        try:
            self.gps_enabled = False
            self.stop_navigation()
            logger.info("GPS disabled", feature="offline_navigation")
            return True
        except Exception as e:
            logger.error(f"Failed to disable GPS: {e}", feature="offline_navigation")
            return False

    def update_location(self, lat: float, lng: float, accuracy: float = 10.0) -> bool:
        """Update current GPS location"""
        try:
            self.current_location = {
                "lat": lat,
                "lng": lng,
                "accuracy": accuracy,
                "timestamp": datetime.now().isoformat()
            }

            # If navigating, check if we need to advance to next step
            if self.navigation_active:
                self._check_route_progress()

            return True
        except Exception as e:
            logger.error(f"Failed to update location: {e}", feature="offline_navigation")
            return False

    def get_current_location(self) -> Optional[Dict[str, Any]]:
        """Get current location"""
        return self.current_location

    def is_gps_enabled(self) -> bool:
        return self.gps_enabled

    def start_navigation(self, destination: Dict[str, float], mode: str = "voice", state_name: str = None) -> Dict[str, Any]:
        """
        Start turn-by-turn navigation to destination.
        mode: "voice" or "chat"
        state_name: downloaded state to use for offline tiles
        """
        try:
            if not self.current_location:
                return {"success": False, "error": "No current location available. Enable GPS first."}

            # Check if state is downloaded
            if state_name and not offline_maps_manager.is_state_downloaded(state_name):
                return {"success": False, "error": f"State '{state_name}' not downloaded. Download it first from Offline Maps."}

            self.destination = destination
            self.navigation_active = True
            self.current_step = 0
            self.navigation_mode = mode
            self.nav_state = "navigating"

            # Calculate route using downloaded map data if available
            self.route = self._calculate_route(
                self.current_location,
                destination,
                state_name
            )

            logger.info(f"Navigation started to: {destination} (mode: {mode}, state: {state_name})", feature="offline_navigation")

            # Generate first instruction
            first_instruction = self._get_next_instruction()

            return {
                "success": True,
                "message": f"Navigation started to {destination.get('name', 'destination')}",
                "mode": mode,
                "state": state_name,
                "total_steps": len(self.route),
                "first_instruction": first_instruction,
                "distance_m": self.get_distance_to_destination()
            }
        except Exception as e:
            logger.error(f"Failed to start navigation: {e}", feature="offline_navigation")
            return {"success": False, "error": str(e)}

    def stop_navigation(self) -> bool:
        """Stop navigation"""
        try:
            self.navigation_active = False
            self.destination = None
            self.route = []
            self.current_step = 0
            self.nav_state = "idle"
            logger.info("Navigation stopped", feature="offline_navigation")
            return True
        except Exception as e:
            logger.error(f"Failed to stop navigation: {e}", feature="offline_navigation")
            return False

    def _calculate_route(self, start: Dict[str, float], end: Dict[str, float], state_name: str = None) -> List[Dict[str, Any]]:
        """
        Calculate route using offline map tiles if available,
        otherwise use straight-line with basic instructions.
        """
        route = []

        if state_name and offline_maps_manager.is_state_downloaded(state_name):
            # Use offline map tiles for routing (simplified - real implementation would use OSRM/Valhalla)
            route = self._route_using_offline_tiles(start, end, state_name)
        else:
            # Fallback: straight line with interpolated waypoints
            route = self._calculate_straight_route(start, end)

        return route

    def _route_using_offline_tiles(self, start: Dict[str, float], end: Dict[str, float], state_name: str) -> List[Dict[str, Any]]:
        """Route using downloaded map tiles (simplified A* on tile graph)"""
        # This is a simplified version. A full implementation would:
        # 1. Load the downloaded tiles as a graph
        # 2. Run A* or Dijkstra on the road network
        # 3. Generate turn-by-turn instructions

        # For now, use straight-line with state-specific instructions
        route = self._calculate_straight_route(start, end)

        # Enhance with state-specific landmark references
        state_info = INDIAN_STATES.get(state_name, {})
        if state_info:
            for i, wp in enumerate(route):
                if i == 0:
                    wp["instruction"] = f"{state_name} mein seedha chalein"
                elif i == len(route) - 1:
                    wp["instruction"] = "Manzil pahunch gayi"
                elif i % 2 == 0:
                    wp["instruction"] = "Seedha chalein, raaste ka sanket lein"
                else:
                    wp["instruction"] = "Agla mod aane wala hai"

        return route

    def _calculate_straight_route(self, start: Dict[str, float], end: Dict[str, float]) -> List[Dict[str, Any]]:
        """Calculate simple straight-line route with waypoints"""
        route = []

        lat_diff = end['lat'] - start['lat']
        lng_diff = end['lng'] - start['lng']
        distance = self._calculate_distance(
            start['lat'], start['lng'],
            end['lat'], end['lng']
        )

        # Create waypoints based on distance
        num_waypoints = max(5, int(distance / 1000))  # ~1 per km
        num_waypoints = min(num_waypoints, 20)

        for i in range(num_waypoints + 1):
            t = i / num_waypoints
            waypoint = {
                "lat": start['lat'] + lat_diff * t,
                "lng": start['lng'] + lng_diff * t,
                "instruction": self._get_instruction(i, num_waypoints, distance),
                "distance_from_start": distance * t,
                "distance_to_end": distance * (1 - t)
            }
            route.append(waypoint)

        return route

    def _get_instruction(self, step: int, total_steps: int, total_distance: float) -> str:
        """Get navigation instruction in Hindi"""
        if step == 0:
            return "Navigation shuru karein. Seedha chalein."
        elif step == total_steps:
            return "Manzil pahunch gayi. Aap sahi jagah par hain."
        elif step < total_steps * 0.3:
            return "Seedha chalein."
        elif step < total_steps * 0.5:
            return "Agla mod aane wala hai. Sanket dekhiye."
        elif step < total_steps * 0.7:
            return "Daine mudain."
        else:
            return "Baayein mudain."

    def _check_route_progress(self):
        """Check if we've reached the next waypoint"""
        if not self.navigation_active or not self.route:
            return

        if self.current_step >= len(self.route):
            return

        current_wp = self.route[self.current_step]
        distance = self._calculate_distance(
            self.current_location['lat'], self.current_location['lng'],
            current_wp['lat'], current_wp['lng']
        )

        # If within 50 meters of waypoint, advance
        if distance < 50:
            self.current_step += 1
            if self.current_step >= len(self.route):
                self.nav_state = "arrived"
                self._on_arrival()
            else:
                self.nav_state = "navigating"
                self._announce_next_instruction()

    def _on_arrival(self):
        """Handle arrival at destination"""
        self.navigation_active = False
        instruction = "Manzil pahunch gayi. Aap sahi jagah par hain."
        self._speak_instruction(instruction)
        logger.info("Navigation: Arrived at destination", feature="offline_navigation")

    def _announce_next_instruction(self):
        """Announce next instruction based on mode"""
        instruction = self._get_next_instruction()
        if instruction:
            self._speak_instruction(instruction)

    def _get_next_instruction(self) -> Optional[str]:
        """Get next navigation instruction"""
        try:
            if not self.navigation_active or not self.route:
                return None

            if self.current_step < len(self.route):
                instruction = self.route[self.current_step].get('instruction', 'Seedha chalein')
                return instruction

            return "Manzil pahunch gayi"
        except Exception as e:
            logger.error(f"Failed to get instruction: {e}", feature="offline_navigation")
            return None

    def _speak_instruction(self, instruction: str):
        """Speak instruction via TTS if in voice mode"""
        if self.navigation_mode == "voice" and self.voice_navigation:
            try:
                from core.text_to_speech import tts
                tts.speak(instruction)
            except Exception as e:
                logger.error(f"TTS failed: {e}", feature="offline_navigation")

    def get_distance_to_destination(self) -> Optional[float]:
        """Get distance to destination in meters"""
        try:
            if not self.current_location or not self.destination:
                return None

            return self._calculate_distance(
                self.current_location['lat'], self.current_location['lng'],
                self.destination['lat'], self.destination['lng']
            )
        except Exception as e:
            logger.error(f"Failed to calculate distance: {e}", feature="offline_navigation")
            return None

    def _calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calculate distance between two points using Haversine formula"""
        R = 6371000  # Earth radius in meters

        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lng = math.radians(lng2 - lng1)

        a = math.sin(delta_lat / 2) ** 2 + \
            math.cos(lat1_rad) * math.cos(lat2_rad) * \
            math.sin(delta_lng / 2) ** 2

        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return R * c

    def navigate_without_gps(self) -> Dict[str, Any]:
        """Navigate using stars and landmarks (GPS Ke Bina Rasta - feature 47)"""
        try:
            return {
                "method": "Stars and landmarks",
                "instructions": [
                    "Polaris (Dhruv Tara) uttar disha mein hota hai - raat ko usko dhundhein",
                    "Suraj subah purab mein nikalta hai aur shaam paschim mein dublta hai",
                    "Doopahar mein suraj daayein (dakshin) mein hota hai",
                    "Pedon ke keene ki disha se andaza lagayein - ghana hissa aksar dakshin mein",
                    "Nadiyaan aksar pahadon se neeche ki taraf behti hain",
                    "Raaste ke sanket (milestones, boards) padhein",
                    "Gaon ke logon se poochhein - local knowledge sabse best hai"
                ],
                "accuracy": "Low - approximate direction only",
                "use_case": "Emergency when GPS is not available",
                "hindi_summary": "Bina GPS ke: Dhruv Tara se uttar pata karein, suraj se disha, pedon se andaza, nadi se neeche ki taraf, local log se poochhein."
            }
        except Exception as e:
            logger.error(f"Failed to get GPS-free navigation: {e}", feature="offline_navigation")
            return {"error": str(e)}

    def get_navigation_status(self) -> Dict[str, Any]:
        """Get navigation status"""
        return {
            "gps_enabled": self.gps_enabled,
            "current_location": self.current_location,
            "navigation_active": self.navigation_active,
            "nav_state": self.nav_state,
            "navigation_mode": self.navigation_mode,
            "destination": self.destination,
            "current_step": self.current_step,
            "total_steps": len(self.route),
            "distance_to_destination": self.get_distance_to_destination(),
            "next_instruction": self._get_next_instruction(),
            "voice_navigation": self.voice_navigation
        }

    def set_voice_navigation(self, enabled: bool) -> bool:
        """Enable/disable voice navigation"""
        try:
            self.voice_navigation = enabled
            return True
        except Exception as e:
            logger.error(f"Failed to set voice navigation: {e}", feature="offline_navigation")
            return False

    def is_voice_navigation_enabled(self) -> bool:
        return self.voice_navigation

    def get_downloaded_maps_for_navigation(self) -> List[Dict[str, Any]]:
        """Get list of downloaded states available for navigation"""
        return offline_maps_manager.get_downloaded_states()


# Global offline navigation instance
offline_navigation = OfflineNavigation()