"""
Pen Drive Backup Module
Backup Jarvis to a single folder/file for sharing via Bluetooth/Pen Drive
One-click Jarvis run from backup
"""

import os
import shutil
import json
import zipfile
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from utils.file_manager import file_manager
from config.settings import settings
from services.backup_scripts import BackupScriptsMixin


class PenDriveBackup(BackupScriptsMixin):
    """Manages Pen Drive backup for Jarvis"""

    def __init__(self):
        self.backup_folder_name = "Jarvis_Backup"
        self.backup_file_name = "jarvis_backup.zip"
        self.backup_dir = "backup"
        self.jarvis_source_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def create_backup(self, backup_path: str = None) -> Dict[str, Any]:
        """Create complete backup of Jarvis to single folder/file"""
        try:
            if backup_path is None:
                backup_path = os.path.join(self.backup_dir, self.backup_file_name)

            # Create backup directory if needed
            os.makedirs(os.path.dirname(backup_path), exist_ok=True)

            # Get all files to backup
            files_to_backup = self._get_files_to_backup()

            # Create zip backup
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in files_to_backup:
                    arcname = os.path.relpath(file_path, self.jarvis_source_dir)
                    zipf.write(file_path, arcname)

            # Create run script for backup
            run_script_path = os.path.join(os.path.dirname(backup_path), "run_jarvis.py")
            self._create_run_script(run_script_path)

            backup_size = os.path.getsize(backup_path) if os.path.exists(backup_path) else 0

            logger.info(f"Backup created: {backup_path} ({backup_size} bytes)", feature="pen_drive_backup")

            return {
                "success": True,
                "backup_path": backup_path,
                "backup_size_bytes": backup_size,
                "backup_size_mb": round(backup_size / (1024 * 1024), 2),
                "files_count": len(files_to_backup),
                "created_at": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to create backup: {e}", feature="pen_drive_backup")
            return {
                "success": False,
                "error": str(e),
                "backup_path": backup_path
            }

    def _get_files_to_backup(self) -> List[str]:
        """Get list of files to include in backup"""
        files_to_backup = []

        # Walk through jarvis_python directory
        for root, dirs, filenames in os.walk(self.jarvis_source_dir):
            # Skip __pycache__ directories
            dirs[:] = [d for d in dirs if d != '__pycache__']

            for filename in filenames:
                file_path = os.path.join(root, filename)
                files_to_backup.append(file_path)

        # Include guides.json from root
        guides_path = os.path.join(os.path.dirname(self.jarvis_source_dir), "guides.json")
        if os.path.exists(guides_path):
            files_to_backup.append(guides_path)

        # Include Phase1_Architecture.md if exists
        arch_path = os.path.join(os.path.dirname(self.jarvis_source_dir), "Phase1_Architecture.md")
        if os.path.exists(arch_path):
            files_to_backup.append(arch_path)

        return files_to_backup

    def restore_from_backup(self, backup_path: str, restore_path: str = None) -> Dict[str, Any]:
        """Restore Jarvis from backup"""
        try:
            if restore_path is None:
                restore_path = os.path.dirname(self.jarvis_source_dir)

            if not os.path.exists(backup_path):
                return {
                    "success": False,
                    "error": f"Backup file not found: {backup_path}"
                }

            # Extract backup
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                zipf.extractall(restore_path)

            logger.info(f"Backup restored to: {restore_path}", feature="pen_drive_backup")

            return {
                "success": True,
                "restore_path": restore_path,
                "restored_at": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to restore backup: {e}", feature="pen_drive_backup")
            return {
                "success": False,
                "error": str(e)
            }

    def get_backup_info(self) -> Dict[str, Any]:
        """Get backup information"""
        backup_path = os.path.join(self.backup_dir, self.backup_file_name)

        if os.path.exists(backup_path):
            backup_size = os.path.getsize(backup_path)
            backup_time = datetime.fromtimestamp(os.path.getctime(backup_path))

            return {
                "exists": True,
                "backup_path": backup_path,
                "size_bytes": backup_size,
                "size_mb": round(backup_size / (1024 * 1024), 2),
                "created_at": backup_time.isoformat(),
                "can_share": True
            }
        else:
            return {
                "exists": False,
                "backup_path": backup_path,
                "size_bytes": 0,
                "size_mb": 0,
                "can_share": False
            }

    def list_available_backups(self) -> List[Dict[str, Any]]:
        """List all available backup files"""
        backups = []

        if os.path.exists(self.backup_dir):
            for filename in os.listdir(self.backup_dir):
                if filename.endswith('.zip'):
                    file_path = os.path.join(self.backup_dir, filename)
                    size = os.path.getsize(file_path)
                    backups.append({
                        "filename": filename,
                        "path": file_path,
                        "size_bytes": size,
                        "size_mb": round(size / (1024 * 1024), 2),
                        "created_at": datetime.fromtimestamp(os.path.getctime(file_path)).isoformat()
                    })

        return backups

    def delete_backup(self, backup_path: str) -> bool:
        """Delete a backup file"""
        try:
            if os.path.exists(backup_path):
                os.remove(backup_path)
                logger.info(f"Backup deleted: {backup_path}", feature="pen_drive_backup")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete backup: {e}", feature="pen_drive_backup")
            return False

    def share_via_bluetooth(self, backup_path: str) -> Dict[str, Any]:
        """Share backup via Bluetooth"""
        try:
            if not os.path.exists(backup_path):
                return {
                    "success": False,
                    "error": "Backup file not found"
                }

            # In real Android implementation, this would use Bluetooth APIs
            # For now, simulate sharing
            logger.info(f"Sharing backup via Bluetooth: {backup_path}", feature="pen_drive_backup")

            return {
                "success": True,
                "shared_via": "Bluetooth",
                "backup_path": backup_path,
                "shared_at": datetime.now().isoformat(),
                "message": "Backup file ready for Bluetooth sharing"
            }
        except Exception as e:
            logger.error(f"Failed to share via Bluetooth: {e}", feature="pen_drive_backup")
            return {
                "success": False,
                "error": str(e)
            }

    def create_single_folder_backup(self, output_path: str = None) -> Dict[str, Any]:
        """Create single folder backup (for click-to-run feature)"""
        try:
            if output_path is None:
                output_path = os.path.join(self.backup_dir, self.backup_folder_name)

            # Remove existing folder if exists
            if os.path.exists(output_path):
                shutil.rmtree(output_path)

            # Create output directory
            os.makedirs(output_path, exist_ok=True)

            # Copy all jarvis files
            jarvis_backup_dir = os.path.join(output_path, "jarvis_python")
            shutil.copytree(self.jarvis_source_dir, jarvis_backup_dir,
                           ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))

            # Copy guides.json
            guides_src = os.path.join(os.path.dirname(self.jarvis_source_dir), "guides.json")
            if os.path.exists(guides_src):
                shutil.copy2(guides_src, output_path)

            # Create run script
            run_script_path = os.path.join(output_path, "run_jarvis.py")
            self._create_run_script(run_script_path)

            # Create README
            readme_path = os.path.join(output_path, "README.txt")
            self._create_readme(readme_path)

            folder_size = self._get_folder_size(output_path)

            logger.info(f"Single folder backup created: {output_path}", feature="pen_drive_backup")

            return {
                "success": True,
                "folder_path": output_path,
                "folder_size_bytes": folder_size,
                "folder_size_mb": round(folder_size / (1024 * 1024), 2),
                "created_at": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to create single folder backup: {e}", feature="pen_drive_backup")
            return {
                "success": False,
                "error": str(e)
            }

    def get_backup_status(self) -> Dict[str, Any]:
        """Get backup status"""
        info = self.get_backup_info()
        return {
            "backup_exists": info["exists"],
            "backup_size_mb": info["size_mb"],
            "can_share": info["can_share"],
            "last_backup": info.get("created_at", "")
        }


# Global pen drive backup instance
pen_drive_backup = PenDriveBackup()