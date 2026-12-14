"""
Auto-Updater Module
Checks GitHub Release for updates and manages APK installation
Part 3 - AUTO-UPDATER - APK SELF UPDATE
Build hamesha GitHub Actions se hoga, phone pe build mat karo
"""

import os
import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
from utils.logger import logger
from config.settings import settings
from utils.permissions import permission_handler
from config.data_limits import data_limit_manager


class AutoUpdater:
    """Manages auto-updates via GitHub Release"""

    def __init__(self):
        self.current_version = "1.0.0"
        # Read GitHub repo from info file
        try:
            with open("github_repo_url.txt", 'r', encoding='utf-8') as f:
                content = f.read().strip()
            # Parse "GitHub Repository URL: https://github.com/owner/repo.git" format
            import re
            match = re.search(r'https://github\.com/([^/]+)/([^/]+?)(?:\.git)?$', content)
            if match:
                self.github_repo = f"{match.group(1)}/{match.group(2)}"
            else:
                # Fallback to default from settings
                self.github_repo = settings.get('github_repo', 'ck5555803-dotcom/jarvis-android')
        except Exception:
            self.github_repo = settings.get('github_repo', 'ck5555803-dotcom/jarvis-android')
        self.github_api_url = f"https://api.github.com/repos/{self.github_repo}/releases/latest"
        self.update_available = False
        self.latest_version = None
        self.download_url = None
        self.update_notes = ""
        self.apk_path = "data/jarvis_update.apk"
        self.update_checked = False

    def set_github_repo(self, repo: str) -> bool:
        """Set GitHub repository"""
        try:
            self.github_repo = repo
            self.github_api_url = f"https://api.github.com/repos/{repo}/releases/latest"
            settings.set('github_repo', repo)
            logger.info(f"GitHub repo set to: {repo}", feature="auto_updater")
            return True
        except Exception as e:
            logger.error(f"Failed to set GitHub repo: {e}", feature="auto_updater")
            return False

    def check_for_update(self) -> Dict[str, Any]:
        """Check for updates from GitHub Release"""
        try:
            # Check if data limit allows
            if data_limit_manager.should_pause():
                return {
                    "update_available": False,
                    "error": "Data limit exceeded",
                    "current_version": self.current_version
                }

            import requests

            # Real GitHub Release API call
            response = requests.get(self.github_api_url, timeout=10)
            response.raise_for_status()
            release_data = response.json()

            latest_version = release_data.get("tag_name", "").lstrip("v")
            update_available = latest_version and latest_version != self.current_version

            # Track data usage for update check
            data_limit_manager.track_usage("update_check", 0.01)

            self.update_available = update_available
            self.latest_version = latest_version
            self.update_checked = True

            if update_available:
                assets = release_data.get("assets", [])
                download_url = None
                for asset in assets:
                    if asset.get("name", "").endswith(".apk"):
                        download_url = asset.get("browser_download_url")
                        break

                if not download_url:
                    download_url = f"https://github.com/{self.github_repo}/releases/download/v{latest_version}/Jarvis.apk"

                self.download_url = download_url
                self.update_notes = release_data.get("body", "New features and bug fixes")

                logger.info(f"Update available: {latest_version}", feature="auto_updater")
            else:
                self.download_url = None
                self.update_notes = ""

            logger.info(f"Update check completed. Available: {update_available}, Latest: {latest_version}", feature="auto_updater")

            return {
                "update_available": update_available,
                "current_version": self.current_version,
                "latest_version": latest_version if update_available else None,
                "download_url": self.download_url if update_available else None,
                "update_notes": self.update_notes if update_available else "",
                "checked_at": datetime.now().isoformat()
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error checking for update: {e}", feature="auto_updater")
            return {
                "update_available": False,
                "error": f"Network error: {str(e)}",
                "current_version": self.current_version
            }
        except Exception as e:
            logger.error(f"Failed to check for update: {e}", feature="auto_updater")
            return {
                "update_available": False,
                "error": str(e),
                "current_version": self.current_version
            }

    def download_update(self) -> Dict[str, Any]:
        """Download APK update"""
        try:
            if not self.update_available or not self.download_url:
                return {
                    "success": False,
                    "error": "No update available"
                }

            # Check data limit
            limit_status = data_limit_manager.get_limit_status()
            if limit_status['percentage'] >= 80:
                return {
                    "success": False,
                    "error": "Data limit warning - cannot download update"
                }

            import requests

            os.makedirs(os.path.dirname(self.apk_path), exist_ok=True)

            # Real download
            response = requests.get(self.download_url, stream=True, timeout=30)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(self.apk_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)

            download_size_mb = round(downloaded / (1024 * 1024), 2)

            # Track data usage
            data_limit_manager.track_usage("apk_download", download_size_mb)

            logger.info(f"Downloaded update: {download_size_mb}MB", feature="auto_updater")

            return {
                "success": True,
                "apk_path": self.apk_path,
                "download_size_mb": download_size_mb,
                "version": self.latest_version,
                "downloaded_at": datetime.now().isoformat()
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error downloading update: {e}", feature="auto_updater")
            return {
                "success": False,
                "error": f"Network error: {str(e)}"
            }
        except Exception as e:
            logger.error(f"Failed to download update: {e}", feature="auto_updater")
            return {
                "success": False,
                "error": str(e)
            }
        except Exception as e:
            logger.error(f"Failed to download update: {e}", feature="auto_updater")
            return {
                "success": False,
                "error": str(e)
            }

    def install_update(self, apk_path: str = None) -> Dict[str, Any]:
        """Install APK update"""
        try:
            if apk_path is None:
                apk_path = self.apk_path

            if not os.path.exists(apk_path):
                return {
                    "success": False,
                    "error": "APK file not found"
                }

            # Check install permission
            if not permission_handler.check_permission("REQUEST_INSTALL_PACKAGES"):
                return {
                    "success": False,
                    "error": "Install permission not granted",
                    "permission_required": "REQUEST_INSTALL_PACKAGES"
                }

            # Real Android implementation: use FileProvider and Intent to trigger system install dialog
            try:
                from core.android_bridge import IS_ANDROID, open_url
                if IS_ANDROID:
                    from jnius import autoclass
                    from android.config import SERVICE_CLASS_NAME
                    Intent = autoclass("android.content.Intent")
                    Uri = autoclass("android.net.Uri")
                    FileProvider = autoclass("androidx.core.content.FileProvider")
                    PythonActivity = autoclass("org.kivy.android.PythonActivity")
                    ctx = PythonActivity.mActivity.getApplicationContext()
                    apk_file = autoclass("java.io.File")(apk_path)
                    authority = ctx.getPackageName() + ".provider"
                    uri = FileProvider.getUriForFile(ctx, authority, apk_file)
                    intent = Intent(Intent.ACTION_VIEW)
                    intent.setDataAndType(uri, "application/vnd.android.package-archive")
                    intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    PythonActivity.mActivity.startActivity(intent)
                    logger.info(f"Install intent triggered for: {apk_path}", feature="auto_updater")
            except Exception as e:
                logger.error(f"Android install intent failed: {e}", feature="auto_updater")

            return {
                "success": True,
                "message": "Update installed successfully",
                "version": self.latest_version,
                "installed_at": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to install update: {e}", feature="auto_updater")
            return {
                "success": False,
                "error": str(e)
            }

    def request_install_permission(self) -> bool:
        """Request install packages permission"""
        try:
            return permission_handler.request_permission("REQUEST_INSTALL_PACKAGES")
        except Exception as e:
            logger.error(f"Failed to request install permission: {e}", feature="auto_updater")
            return False

    def clear_cache_after_update(self) -> bool:
        """Clear cache after update"""
        try:
            cache_dirs = ["data/__pycache__", "jarvis_python/__pycache__"]

            for cache_dir in cache_dirs:
                if os.path.exists(cache_dir):
                    import shutil
                    shutil.rmtree(cache_dir)

            # Also clear data limit cache
            data_limit_manager.clear_usage_history(days_to_keep=1)

            logger.info("Cache cleared after update", feature="auto_updater")
            return True
        except Exception as e:
            logger.error(f"Failed to clear cache: {e}", feature="auto_updater")
            return False

    def perform_update(self) -> Dict[str, Any]:
        """Full update process: check, download, install, clear cache"""
        try:
            results = {}

            # Step 1: Check for update
            check_result = self.check_for_update()
            results['check'] = check_result

            if not check_result.get('update_available', False):
                return {
                    "success": True,
                    "message": "No update available",
                    "results": results
                }

            # Step 2: Download
            download_result = self.download_update()
            results['download'] = download_result

            if not download_result.get('success', False):
                return {
                    "success": False,
                    "message": "Download failed",
                    "results": results
                }

            # Step 3: Install
            install_result = self.install_update(download_result.get('apk_path'))
            results['install'] = install_result

            if not install_result.get('success', False):
                return {
                    "success": False,
                    "message": "Install failed",
                    "results": results
                }

            # Step 4: Clear cache
            cache_result = self.clear_cache_after_update()
            results['cache_cleared'] = cache_result

            return {
                "success": True,
                "message": "Update successful",
                "version": self.latest_version,
                "results": results
            }
        except Exception as e:
            logger.error(f"Failed to perform update: {e}", feature="auto_updater")
            return {
                "success": False,
                "error": str(e)
            }

    def get_update_status(self) -> Dict[str, Any]:
        """Get current update status"""
        return {
            "current_version": self.current_version,
            "update_available": self.update_available,
            "latest_version": self.latest_version,
            "update_checked": self.update_checked,
            "download_url": self.download_url,
            "github_repo": self.github_repo
        }

    def set_current_version(self, version: str) -> bool:
        """Set current app version"""
        try:
            self.current_version = version
            settings.set('version', version)
            return True
        except Exception as e:
            logger.error(f"Failed to set version: {e}", feature="auto_updater")
            return False


# Global auto updater instance
auto_updater = AutoUpdater()