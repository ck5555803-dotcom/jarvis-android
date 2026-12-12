"""
File Manager Module
Copy, cut, paste, and file operations
Part of feature: Phone Bridge (Feature 42)
"""

import os
import shutil
from typing import Dict, Any, List, Optional
from utils.logger import logger
from core.android_bridge import open_url, IS_ANDROID


class FileManager:
    """File management operations for Android."""

    @staticmethod
    def list_directory(path: str) -> Dict[str, Any]:
        """List files and directories"""
        try:
            if not IS_ANDROID:
                # Desktop fallback
                if not os.path.exists(path):
                    return {"success": False, "message": "Path nahi mila", "items": []}
                items = []
                for item in os.listdir(path):
                    item_path = os.path.join(path, item)
                    is_dir = os.path.isdir(item_path)
                    items.append({
                        "name": item,
                        "path": item_path,
                        "is_directory": is_dir,
                        "size": os.path.getsize(item_path) if not is_dir else None
                    })
                return {"success": True, "message": "Directory list", "items": items}

            # On Android, would use Storage Access Framework
            logger.info("File listing requires Android SAF", feature="file_manager")
            return {"success": False, "message": "Android file listing not implemented in desktop mode", "items": []}
        except Exception as e:
            logger.error(f"Failed to list directory {path}: {e}", feature="file_manager")
            return {"success": False, "error": str(e), "items": []}

    @staticmethod
    def copy_file(src: str, dst: str) -> Dict[str, Any]:
        """Copy file from src to dst"""
        try:
            if not os.path.exists(src):
                return {"success": False, "message": "Source file nahi mila"}

            # Ensure destination directory exists
            dst_dir = os.path.dirname(dst)
            if dst_dir and not os.path.exists(dst_dir):
                os.makedirs(dst_dir, exist_ok=True)

            shutil.copy2(src, dst)
            logger.info(f"Copied {src} to {dst}", feature="file_manager")
            return {"success": True, "message": "File copy ho gaya"}
        except Exception as e:
            logger.error(f"Failed to copy {src} to {dst}: {e}", feature="file_manager")
            return {"success": False, "error": str(e), "message": "File copy fail"}

    @staticmethod
    def move_file(src: str, dst: str) -> Dict[str, Any]:
        """Move file from src to dst"""
        try:
            if not os.path.exists(src):
                return {"success": False, "message": "Source file nahi mila"}

            # Ensure destination directory exists
            dst_dir = os.path.dirname(dst)
            if dst_dir and not os.path.exists(dst_dir):
                os.makedirs(dst_dir, exist_ok=True)

            shutil.move(src, dst)
            logger.info(f"Moved {src} to {dst}", feature="file_manager")
            return {"success": True, "message": "File move ho gaya"}
        except Exception as e:
            logger.error(f"Failed to move {src} to {dst}: {e}", feature="file_manager")
            return {"success": False, "error": str(e), "message": "File move fail"}

    @staticmethod
    def delete_file(path: str) -> Dict[str, Any]:
        """Delete file or directory"""
        try:
            if not os.path.exists(path):
                return {"success": False, "message": "File nahi mila"

}
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
            logger.info(f"Deleted {path}", feature="file_manager")
            return {"success": True, "message": "File delete ho gaya"}
        except Exception as e:
            logger.error(f"Failed to delete {path}: {e}", feature="file_manager")
            return {"success": False, "error": str(e), "message": "File delete fail"}


# Global instance
file_manager = FileManager()