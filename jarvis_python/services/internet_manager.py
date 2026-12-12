"""
Internet Manager Module
Auto ON/OFF control and background web search
Part of feature: Internet Features & Data Management (Feature 44)
"""

import os
import json
import threading
import time
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
from utils.logger import logger
from config.data_limits import data_limit_manager


class InternetState:
    """Internet connectivity state management."""

    WIFI = "wifi"
    MOBILE = "mobile"
    NONE = "none"

    def __init__(self):
        self.state = self._detect_state()
        self.last_check = datetime.now().isoformat()
        self._update_callback = None

    def _detect_state(self) -> str:
        """Detect current internet state"""
        # On real Android, would check ConnectivityManager
        # For now, return based on IS_ANDROID
        from core.android_bridge import IS_ANDROID
        if IS_ANDROID:
            # Would check NetworkInfo here
            return self.WIFI  # Simplified
        else:
            # Desktop: check if network available
            return self.WIFI

    def get_state(self) -> str:
        """Get current internet state"""
        return self.state

    def set_state(self, state: str) -> None:
        """Set internet state"""
        self.state = state
        self.last_check = datetime.now().isoformat()
        if self._update_callback:
            self._update_callback(state)

    def set_update_callback(self, callback: Callable[[str], None]) -> None:
        """Set callback for state changes"""
        self._update_callback = callback


# Global internet state
internet_state = InternetState()


class InternetManager:
    """Manages auto ON/OFF internet and background web search."""

    def __init__(self):
        self.internet_on = True  # Default: internet ON
        self.auto_switch = True  # Auto switch based on data limits
        self.background_search = False
        self.search_callback = None
        self._stop_event = threading.Event()
        self._search_thread = None
        self.search_history = []

    def toggle_internet(self) -> Dict[str, Any]:
        """Manual toggle of internet ON/OFF"""
        try:
            self.internet_on = not self.internet_on
            state_text = "ON" if self.internet_on else "OFF"
            logger.info(f"Internet set to {state_text}", feature="internet_manager")

            # If turning OFF, stop background search
            if not self.internet_on and self.background_search:
                self.stop_background_search()

            return {
                "success": True,
                "internet_on": self.internet_on,
                "message": f"Internet {state_text} kar diya gaya."
            }
        except Exception as e:
            logger.error(f"Failed to toggle internet: {e}", feature="internet_manager")
            return {
                "success": False,
                "error": str(e),
                "message": "Internet toggle fail"
            }

    def is_internet_on(self) -> bool:
        """Check if internet is considered ON"""
        return self.internet_on

    def set_auto_switch(self, enabled: bool) -> None:
        """Auto switch internet based on data limits"""
        self.auto_switch = enabled
        logger.info(f"Auto internet switch {'enabled' if enabled else 'disabled'}", feature="internet_manager")

    def should_auto_switch(self) -> bool:
        """Check if auto switch is enabled"""
        return self.auto_switch

    def start_background_search(self, query: str, callback: Callable[[Dict], None]) -> Dict[str, Any]:
        """Start background web search"""
        try:
            if self.background_search:
                return {
                    "success": False,
                    "message": "Background search already running"
                }

            self.search_callback = callback
            self._stop_event = threading.Event()
            self._search_thread = threading.Thread(
                target=self._background_search_worker,
                args=(query,),
                daemon=True
            )
            self._search_thread.start()
            self.background_search = True

            return {
                "success": True,
                "message": "Background search shuru ho gaya"
            }
        except Exception as e:
            logger.error(f"Failed to start background search: {e}", feature="internet_manager")
            return {
                "success": False,
                "error": str(e),
                "message": "Background search start fail"
            }

    def stop_background_search(self) -> Dict[str, Any]:
        """Stop background web search"""
        try:
            self._stop_event.set()
            if self._search_thread and self._search_thread.is_alive():
                self._search_thread.join(timeout=3.0)
            self.background_search = False
            self.search_callback = None

            return {
                "success": True,
                "message": "Background search band ho gayi"
            }
        except Exception as e:
            logger.error(f"Failed to stop background search: {e}", feature="internet_manager")
            return {
                "success": False,
                "error": str(e),
                "message": "Background search stop fail"
            }

    def _background_search_worker(self, query: str):
        """Background search worker"""
        try:
            import requests

            # Simulate web search - in real implementation would use search API
            # Respect data limits
            limit_status = data_limit_manager.get_limit_status()
            if limit_status['pct'] >= 80:
                # Don't search if near limit
                if self.search_callback:
                    self.search_callback({
                        "status": "error",
                        "message": "Data limit naheen - search band rakha gaya"
                    })
                return

            # Simulate search with delay
            time.sleep(2)  # Would be actual HTTP request

            # Result
            result = {
                "status": "complete",
                "query": query,
                "results": [
                    {
                        "title": f"Search result for: {query}",
                        "url": f"https://example.com/search?q={query}",
                        "snippet": f"Relevant information about {query}"
                    }
                ],
                "search_time": time.time()
            }

            if self.search_callback:
                self.search_callback(result)

        except Exception as e:
            logger.error(f"Background search worker error: {e}", feature="internet_manager")
            if self.search_callback:
                self.search_callback({
                    "status": "error",
                    "message": str(e)
                })

    def add_to_search_history(self, query: str, results_count: int):
        """Add to search history"""
        self.search_history.append({
            "query": query,
            "results_count": results_count,
            "timestamp": datetime.now().isoformat()
        })

        # Keep only last 20 searches
        if len(self.search_history) > 20:
            self.search_history = self.search_history[-20:]


# Global internet manager instance
internet_manager = InternetManager()


def check_internet_connectivity() -> str:
    """Check internet connectivity - returns state string"""
    return internet_state.get_state()


def set_internet_state(state: str) -> None:
    """Set internet state from anywhere"""
    internet_state.set_state(state)