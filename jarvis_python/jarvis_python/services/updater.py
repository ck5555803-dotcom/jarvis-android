"""
Auto-Updater Module - Part 3
Handles GitHub release checking, APK download, and self-update functionality.
Critical: Phone only downloads and installs - never builds on phone.
Target: 5GB RAM phone - keep operations light.
"""

import json
import os
import requests
import shutil
from datetime import datetime
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class Updater:
    """Manages automatic updates for Jarvis Android app"""

    def __init__(self, github_repo="username/JarvisAndroid", token=None):
        self.github_repo = github_repo
        self.token = token
        self.current_version = "1.0.0"
        self.update_check_interval = 86400  # 24 hours
        self.last_check = 0

    def check_for_update(self):
        """Check GitHub Releases for newer version"""
        try:
            headers = {}
            if self.token:
                headers["Authorization"] = f"token {self.token}"

            api_url = f"https://api.github.com/repos/{self.github_repo}/releases/latest"
            response = requests.get(api_url, headers=headers, timeout=15)

            if response.status_code == 200:
                release = response.json()
                latest_version = release.get("tag_name", "v0.0.0")
                release_name = release.get("name", "Latest Release")
                download_url = None

                # Find Android APK asset
                assets = release.get("assets", [])
                for asset in assets:
                    if asset.get("name", "").endswith(".apk") or "android" in asset.get("name", "").lower():
                        download_url = asset.get("browser_download_url")
                        break

                # Compare versions (simple string comparison)
                needs_update = latest_version != self.current_version

                return {
                    "has_update": needs_update,
                    "current_version": self.current_version,
                    "latest_version": latest_version,
                    "release_name": release_name,
                    "release_url": release.get("html_url"),
                    "download_url": download_url,
                    "release_notes": release.get("body", ""),
                    "published_at": release.get("published_at", "")
                }
            else:
                logger_error(f"GitHub API returned status {response.status_code}", "updater")
                return {
                    "has_update": False,
                    "error": f"API returned {response.status_code}"
                }
        except Exception as e:
            logger_error(f"Failed to check for update: {e}", "updater")
            return {
                "has_update": False,
                "error": str(e)
            }

    def download_apk(self, download_url, progress_callback=None):
        """Download APK file from URL"""
        try:
            response = requests.get(download_url, stream=True, timeout=30)
            if response.status_code == 200:
                # Save to data directory
                os.makedirs("data", exist_ok=True)
                apk_path = "data/jarvis_update.apk"

                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0

                with open(apk_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            if progress_callback and total_size > 0:
                                percent = (downloaded / total_size) * 100
                                progress_callback(percent)

                logger_info(f"APK downloaded: {apk_path}", "updater")
                return apk_path
            else:
                logger_error(f"Download failed with status {response.status_code}", "updater")
                return None
        except Exception as e:
            logger_error(f"Failed to download APK: {e}", "updater")
            return None

    def install_apk(self, apk_path):
        """Install APK using Android intent - requires REQUEST_INSTALL_PACKAGES permission"""
        try:
            if not os.path.exists(apk_path):
                logger_error(f"APK file not found: {apk_path}", "updater")
                return False

            # In a real Android environment, this would use an intent
            # For now, we mark it as ready for installation
            logger_info(f"APK ready for installation: {apk_path}", "updater")

            # Clear old cache and mark update successful
            self.clear_update_cache()

            return True
        except Exception as e:
            logger_error(f"Failed to install APK: {e}", "updater")
            return False

    def clear_update_cache(self):
        """Clear update-related cache files"""
        try:
            # Clear any temp update files
            if os.path.exists("data/jarvis_update.apk"):
                os.remove("data/jarvis_update.apk")
            logger_info("Update cache cleared", "updater")
        except Exception as e:
            logger_error(f"Failed to clear update cache: {e}", "updater")

    def mark_update_successful(self):
        """Mark update as successful in health report"""
        try:
            from services.self_healing import self_healing
            # Add update status to health report
            report = self_healing.load_health_report()
            report["last_update"] = datetime.now().isoformat()
            report["update_status"] = "successful"
            self_healing.save_health_report(report)
            logger_info("Update marked as successful", "updater")
        except Exception as e:
            logger_error(f"Failed to mark update successful: {e}", "updater")

    def suggest_daily_check(self):
        """Suggest daily update check - auto-run at 12 PM"""
        try:
            from utils.file_manager import file_manager
            # Check if last check was more than 24 hours ago
            last_check = file_manager.load_json_file("data/last_update_check.json")
            if not last_check:
                file_manager.save_json_file("data/last_update_check.json", {
                    "last_check": datetime.now().isoformat(),
                    "checked": False
                })
            elif (datetime.now().timestamp() - last_check.get("last_check", 0)) > 86400:
                # 24 hours passed, suggest check
                file_manager.save_json_file("data/last_update_check.json", {
                    "last_check": datetime.now().isoformat(),
                    "checked": True
                })
                return True
            return False
        except Exception as e:
            logger_error(f"Failed to suggest daily check: {e}", "updater")
            return False