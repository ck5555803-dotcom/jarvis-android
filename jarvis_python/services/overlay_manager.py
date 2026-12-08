"""
Overlay Manager Module
Handles overlay icon and window management
"""

import os
from datetime import datetime
from typing import Dict, Any
from utils.logger import logger


class OverlayManager:
    """Manages Jarvis overlay icon and window"""

    def __init__(self):
        self.overlay_file = "data/overlay_config.json"
        self.enabled = False
        self.position = {"x": 0, "y": 0}
        self.size = "medium"
        self.color = "yellow"

    def load_config(self) -> Dict[str, Any]:
        """Load overlay configuration"""
        try:
            if os.path.exists(self.overlay_file):
                with open(self.overlay_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.enabled = config.get('enabled', False)
                    self.position = config.get('position', {"x": 0, "y": 0})
                    self.size = config.get('size', 'medium')
                    self.color = config.get('color', 'yellow')
                    return config
        except Exception as e:
            logger.error(f"Failed to load overlay config: {e}", feature="overlay_manager")
        return self.get_default_config()

    def save_config(self) -> bool:
        """Save overlay configuration"""
        try:
            config = self.get_current_config()
            with open(self.overlay_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save overlay config: {e}", feature="overlay_manager")
            return False

    def get_default_config(self) -> Dict[str, Any]:
        """Get default overlay configuration"""
        return {
            "enabled": False,
            "position": {"x": 0, "y": 0},
            "size": "medium",
            "color": "yellow",
            "created_at": datetime.now().isoformat()
        }

    def get_current_config(self) -> Dict[str, Any]:
        """Get current overlay configuration"""
        return {
            "enabled": self.enabled,
            "position": self.position,
            "size": self.size,
            "color": self.color,
            "last_updated": datetime.now().isoformat()
        }

    def enable(self) -> bool:
        """Enable overlay"""
        try:
            self.enabled = True
            return self.save_config()
        except Exception as e:
            logger.error(f"Failed to enable overlay: {e}", feature="overlay_manager")
            return False

    def disable(self) -> bool:
        """Disable overlay"""
        try:
            self.enabled = False
            return self.save_config()
        except Exception as e:
            logger.error(f"Failed to disable overlay: {e}", feature="overlay_manager")
            return False

    def toggle(self) -> bool:
        """Toggle overlay status"""
        if self.enabled:
            return self.disable()
        else:
            return self.enable()

    def set_position(self, x: int, y: int) -> bool:
        """Set overlay position"""
        try:
            self.position = {"x": x, "y": y}
            return self.save_config()
        except Exception as e:
            logger.error(f"Failed to set position: {e}", feature="overlay_manager")
            return False

    def set_size(self, size: str) -> bool:
        """Set overlay size"""
        try:
            valid_sizes = ["small", "medium", "large"]
            if size not in valid_sizes:
                logger.error(f"Invalid size: {size}", feature="overlay_manager")
                return False

            self.size = size
            return self.save_config()
        except Exception as e:
            logger.error(f"Failed to set size: {e}", feature="overlay_manager")
            return False

    def set_color(self, color: str) -> bool:
        """Set overlay color"""
        try:
            valid_colors = ["yellow", "red", "blue", "green", "orange"]
            if color not in valid_colors:
                logger.error(f"Invalid color: {color}", feature="overlay_manager")
                return False

            self.color = color
            return self.save_config()
        except Exception as e:
            logger.error(f"Failed to set color: {e}", feature="overlay_manager")
            return False

    def is_enabled(self) -> bool:
        """Check if overlay is enabled"""
        return self.enabled

    def get_overlay_info(self) -> Dict[str, Any]:
        """Get overlay information"""
        return {
            "enabled": self.enabled,
            "position": self.position,
            "size": self.size,
            "color": self.color,
            "display": "Always visible while running (screen ON or OFF)"
        }

    def get_icon_style(self) -> Dict[str, Any]:
        """Get icon styling information"""
        return {
            "name": "Jarvis",
            "style": "Siri-like",
            "color": self.color,
            "size": {
                "small": "32x32",
                "medium": "48x48",
                "large": "64x64"
            }.get(self.size, "48x48"),
            "animation": "Continuous pulse animation",
            "draggable": True,
            "display": "Always visible while running, until screen OFF or AI OFF"
        }


# Global overlay manager instance
overlay_manager = OverlayManager()