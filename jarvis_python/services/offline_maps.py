"""
Offline Maps Module
Handles OpenStreetMap/MapLibre tile downloading for Indian states.
Uses MapLibre GL native or raster tiles for offline navigation.
"""

import os
import json
import threading
import time
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
from utils.logger import logger
from utils.file_manager import file_manager
from config.settings import settings
from config.data_limits import data_limit_manager


# Indian states with approximate tile counts and sizes (zoom 0-14)
# Based on OSM tile coverage estimates
INDIAN_STATES = {
    "Andaman and Nicobar Islands": {"bbox": [92.0, 6.5, 94.0, 14.0], "size_mb": 15},
    "Andhra Pradesh": {"bbox": [76.5, 12.5, 84.5, 19.5], "size_mb": 120},
    "Arunachal Pradesh": {"bbox": [91.5, 26.5, 97.5, 29.5], "size_mb": 85},
    "Assam": {"bbox": [89.5, 24.0, 96.0, 28.0], "size_mb": 95},
    "Bihar": {"bbox": [83.0, 24.0, 88.5, 27.5], "size_mb": 110},
    "Chandigarh": {"bbox": [76.5, 30.5, 77.0, 31.0], "size_mb": 5},
    "Chhattisgarh": {"bbox": [80.0, 17.5, 84.5, 24.0], "size_mb": 90},
    "Dadra and Nagar Haveli and Daman and Diu": {"bbox": [72.5, 20.0, 73.5, 20.5], "size_mb": 3},
    "Delhi": {"bbox": [76.8, 28.4, 77.3, 28.9], "size_mb": 25},
    "Goa": {"bbox": [73.5, 15.0, 74.5, 15.8], "size_mb": 12},
    "Gujarat": {"bbox": [68.0, 20.0, 74.5, 24.5], "size_mb": 160},
    "Haryana": {"bbox": [74.5, 27.5, 77.5, 31.0], "size_mb": 55},
    "Himachal Pradesh": {"bbox": [75.5, 30.0, 79.0, 33.5], "size_mb": 75},
    "Jammu and Kashmir": {"bbox": [72.5, 32.0, 80.5, 37.0], "size_mb": 140},
    "Jharkhand": {"bbox": [83.5, 21.5, 88.0, 25.5], "size_mb": 85},
    "Karnataka": {"bbox": [74.0, 11.5, 78.5, 18.5], "size_mb": 145},
    "Kerala": {"bbox": [74.5, 8.0, 77.5, 12.8], "size_mb": 80},
    "Ladakh": {"bbox": [75.5, 32.0, 80.0, 37.0], "size_mb": 100},
    "Lakshadweep": {"bbox": [71.5, 8.0, 74.0, 12.0], "size_mb": 2},
    "Madhya Pradesh": {"bbox": [74.0, 21.0, 82.5, 26.5], "size_mb": 180},
    "Maharashtra": {"bbox": [72.5, 15.5, 81.0, 22.0], "size_mb": 190},
    "Manipur": {"bbox": [93.0, 23.8, 94.8, 25.8], "size_mb": 25},
    "Meghalaya": {"bbox": [89.5, 25.0, 92.8, 26.5], "size_mb": 25},
    "Mizoram": {"bbox": [92.0, 21.8, 93.5, 24.5], "size_mb": 20},
    "Nagaland": {"bbox": [93.0, 25.0, 95.5, 27.0], "size_mb": 20},
    "Odisha": {"bbox": [81.0, 17.5, 87.5, 22.5], "size_mb": 115},
    "Puducherry": {"bbox": [79.5, 11.5, 80.0, 12.0], "size_mb": 2},
    "Punjab": {"bbox": [73.5, 29.5, 77.0, 32.5], "size_mb": 60},
    "Rajasthan": {"bbox": [69.5, 23.0, 78.5, 30.5], "size_mb": 200},
    "Sikkim": {"bbox": [88.0, 27.0, 89.0, 28.5], "size_mb": 8},
    "Tamil Nadu": {"bbox": [76.0, 8.0, 80.5, 13.5], "size_mb": 130},
    "Telangana": {"bbox": [77.0, 15.5, 81.5, 19.5], "size_mb": 75},
    "Tripura": {"bbox": [91.0, 22.8, 92.5, 24.5], "size_mb": 12},
    "Uttar Pradesh": {"bbox": [77.0, 23.5, 84.5, 30.5], "size_mb": 170},
    "Uttarakhand": {"bbox": [77.5, 28.5, 81.0, 31.5], "size_mb": 65},
    "West Bengal": {"bbox": [85.5, 21.5, 89.5, 27.0], "size_mb": 95},
}


class OfflineMapsManager:
    """Manages offline map downloads for Indian states"""

    def __init__(self):
        self.maps_dir = "external_maps"
        self.metadata_file = os.path.join(self.maps_dir, "maps_metadata.json")
        self.tiles_dir = os.path.join(self.maps_dir, "tiles")
        self.metadata = self._load_metadata()
        self._download_thread = None
        self._stop_download = False
        self._progress_callback = None

    def _load_metadata(self) -> Dict[str, Any]:
        """Load downloaded maps metadata"""
        try:
            if os.path.exists(self.metadata_file):
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load maps metadata: {e}", feature="offline_maps")
        return {"downloaded_states": {}, "last_updated": None}

    def _save_metadata(self) -> bool:
        """Save downloaded maps metadata"""
        try:
            os.makedirs(self.maps_dir, exist_ok=True)
            self.metadata["last_updated"] = datetime.now().isoformat()
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save maps metadata: {e}", feature="offline_maps")
            return False

    def get_all_states(self) -> List[Dict[str, Any]]:
        """Get list of all Indian states with download info"""
        states_list = []
        for name, info in INDIAN_STATES.items():
            downloaded = name in self.metadata.get("downloaded_states", {})
            meta = self.metadata.get("downloaded_states", {}).get(name, {})
            states_list.append({
                "name": name,
                "estimated_size_mb": info["size_mb"],
                "downloaded": downloaded,
                "actual_size_mb": meta.get("size_mb", 0) if downloaded else 0,
                "downloaded_at": meta.get("downloaded_at", "") if downloaded else "",
                "bbox": info["bbox"]
            })
        return states_list

    def get_downloaded_states(self) -> List[Dict[str, Any]]:
        """Get list of downloaded states"""
        downloaded = []
        for name, meta in self.metadata.get("downloaded_states", {}).items():
            downloaded.append({
                "name": name,
                "size_mb": meta.get("size_mb", 0),
                "downloaded_at": meta.get("downloaded_at", ""),
                "bbox": INDIAN_STATES.get(name, {}).get("bbox", []),
                "tile_count": meta.get("tile_count", 0)
            })
        return downloaded

    def is_state_downloaded(self, state_name: str) -> bool:
        """Check if a state is downloaded"""
        return state_name in self.metadata.get("downloaded_states", {})

    def get_total_downloaded_size(self) -> int:
        """Get total size of downloaded maps in MB"""
        total = 0
        for meta in self.metadata.get("downloaded_states", {}).values():
            total += meta.get("size_mb", 0)
        return total

    def estimate_download_size(self, state_names: List[str]) -> int:
        """Estimate total download size for selected states"""
        total = 0
        for name in state_names:
            if name in INDIAN_STATES and not self.is_state_downloaded(name):
                total += INDIAN_STATES[name]["size_mb"]
        return total

    def start_download(self, state_names: List[str], progress_callback: Callable[[Dict], None] = None) -> bool:
        """Start downloading selected states"""
        if self._download_thread and self._download_thread.is_alive():
            logger.warning("Download already in progress", feature="offline_maps")
            return False

        # Filter out already downloaded
        to_download = [s for s in state_names if not self.is_state_downloaded(s)]
        if not to_download:
            logger.info("All selected states already downloaded", feature="offline_maps")
            if progress_callback:
                progress_callback({"status": "complete", "message": "Already downloaded"})
            return True

        # Check data limit
        estimated_mb = self.estimate_download_size(to_download)
        limit_status = data_limit_manager.get_limit_status("jarvis")
        if limit_status["remaining_mb"] < estimated_mb:
            logger.warning(f"Insufficient data: need {estimated_mb}MB, have {limit_status['remaining_mb']}MB", feature="offline_maps")
            if progress_callback:
                progress_callback({"status": "error", "message": f"Data limit: need {estimated_mb}MB, have {limit_status['remaining_mb']}MB"})
            return False

        self._stop_download = False
        self._progress_callback = progress_callback

        self._download_thread = threading.Thread(
            target=self._download_worker,
            args=(to_download,),
            daemon=True
        )
        self._download_thread.start()

        return True

    def stop_download(self):
        """Stop current download"""
        self._stop_download = True
        if self._download_thread and self._download_thread.is_alive():
            self._download_thread.join(timeout=5.0)
        logger.info("Map download stopped", feature="offline_maps")

    def _download_worker(self, state_names: List[str]):
        """Background worker for downloading map tiles"""
        try:
            import requests

            total_states = len(state_names)
            completed = 0

            for state_name in state_names:
                if self._stop_download:
                    break

                state_info = INDIAN_STATES.get(state_name)
                if not state_info:
                    continue

                bbox = state_info["bbox"]
                tile_count = 0
                downloaded_mb = 0

                # Download tiles for zoom levels 0-14 (adjustable)
                for zoom in range(0, 15):
                    if self._stop_download:
                        break

                    # Calculate tile range for bbox
                    min_x, max_x = self._lon_to_tile(bbox[0], zoom), self._lon_to_tile(bbox[2], zoom)
                    min_y, max_y = self._lat_to_tile(bbox[1], zoom), self._lat_to_tile(bbox[3], zoom)

                    # Ensure correct order
                    min_x, max_x = min(min_x, max_x), max(min_x, max_x)
                    min_y, max_y = min(min_y, max_y), max(min_y, max_y)

                    for x in range(min_x, max_x + 1):
                        for y in range(min_y, max_y + 1):
                            if self._stop_download:
                                break

                            tile_url = f"https://tile.openstreetmap.org/{zoom}/{x}/{y}.png"
                            tile_path = os.path.join(self.tiles_dir, state_name, str(zoom), str(x), f"{y}.png")

                            try:
                                os.makedirs(os.path.dirname(tile_path), exist_ok=True)

                                response = requests.get(tile_url, timeout=10, headers={'User-Agent': 'Jarvis/1.0'})
                                if response.status_code == 200:
                                    with open(tile_path, 'wb') as f:
                                        f.write(response.content)
                                    tile_count += 1
                                    downloaded_mb += len(response.content) / (1024 * 1024)

                                    # Track data usage
                                    data_limit_manager.add("jarvis", len(response.content) / (1024 * 1024))

                            except Exception as e:
                                logger.error(f"Tile download failed {zoom}/{x}/{y}: {e}", feature="offline_maps")

                            # Progress callback
                            if self._progress_callback:
                                progress = (completed + (tile_count / max(1, (max_x - min_x + 1) * (max_y - min_y + 1)))) / total_states * 100
                                self._progress_callback({
                                    "status": "downloading",
                                    "state": state_name,
                                    "progress": progress,
                                    "tiles_downloaded": tile_count,
                                    "mb_downloaded": round(downloaded_mb, 1)
                                })

                # Save metadata for this state
                self.metadata["downloaded_states"][state_name] = {
                    "size_mb": round(downloaded_mb, 1),
                    "downloaded_at": datetime.now().isoformat(),
                    "tile_count": tile_count,
                    "bbox": bbox
                }
                self._save_metadata()

                completed += 1

                if self._progress_callback:
                    self._progress_callback({
                        "status": "state_complete",
                        "state": state_name,
                        "completed": completed,
                        "total": total_states
                    })

            # Final callback
            if self._progress_callback and not self._stop_download:
                self._progress_callback({
                    "status": "complete",
                    "message": f"Downloaded {completed} states",
                    "total_mb": self.get_total_downloaded_size()
                })

            logger.info(f"Map download complete: {completed}/{total_states} states", feature="offline_maps")

        except Exception as e:
            logger.error(f"Download worker failed: {e}", feature="offline_maps")
            if self._progress_callback:
                self._progress_callback({"status": "error", "message": str(e)})

    def _lon_to_tile(self, lon: float, zoom: int) -> int:
        """Convert longitude to tile X"""
        import math
        return int((lon + 180.0) / 360.0 * (2 ** zoom))

    def _lat_to_tile(self, lat: float, zoom: int) -> int:
        """Convert latitude to tile Y"""
        import math
        lat_rad = math.radians(lat)
        return int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * (2 ** zoom))

    def delete_state(self, state_name: str) -> bool:
        """Delete downloaded state tiles and metadata"""
        try:
            import shutil

            # Delete tiles
            state_tile_dir = os.path.join(self.tiles_dir, state_name)
            if os.path.exists(state_tile_dir):
                shutil.rmtree(state_tile_dir)

            # Remove from metadata
            if state_name in self.metadata.get("downloaded_states", {}):
                del self.metadata["downloaded_states"][state_name]
                self._save_metadata()

            logger.info(f"Deleted state maps: {state_name}", feature="offline_maps")
            return True

        except Exception as e:
            logger.error(f"Failed to delete state {state_name}: {e}", feature="offline_maps")
            return False

    def get_navigation_tiles(self, state_name: str, zoom: int, x: int, y: int) -> Optional[bytes]:
        """Get tile for navigation (offline)"""
        try:
            tile_path = os.path.join(self.tiles_dir, state_name, str(zoom), str(x), f"{y}.png")
            if os.path.exists(tile_path):
                with open(tile_path, 'rb') as f:
                    return f.read()
        except Exception as e:
            logger.error(f"Failed to get tile: {e}", feature="offline_maps")
        return None

    def get_status(self) -> Dict[str, Any]:
        """Get overall status"""
        return {
            "total_downloaded_mb": self.get_total_downloaded_size(),
            "downloaded_count": len(self.metadata.get("downloaded_states", {})),
            "available_states": len(INDIAN_STATES),
            "maps_dir": self.maps_dir
        }


# Global instance
offline_maps_manager = OfflineMapsManager()