"""
Backup Scripts Mixin
Run-script, README aur folder-size helpers (pen_drive_backup.py se split).
"""

import os
from utils.logger import logger


class BackupScriptsMixin:
    """Script/README helpers PenDriveBackup ke liye."""

    def _create_run_script(self, script_path: str) -> bool:
        """Create run script to start Jarvis from backup"""
        try:
            script_content = '''#!/usr/bin/env python3
"""
Jarvis Run Script
Double-click this file to start Jarvis from backup
"""

import os
import sys

# Add jarvis_python directory to path
jarvis_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jarvis_python")
sys.path.insert(0, jarvis_dir)
sys.path.insert(0, os.path.dirname(jarvis_dir))

from jarvis_python.main import main

if __name__ == "__main__":
    sys.exit(main())
'''

            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)

            return True
        except Exception as e:
            logger.error(f"Failed to create run script: {e}", feature="pen_drive_backup")
            return False

    def _create_readme(self, readme_path: str) -> bool:
        """Create README for backup folder"""
        try:
            readme_content = """Jarvis AI Assistant - Backup Folder
====================================

HOW TO RUN JARVIS FROM BACKUP:

1. Double-click "run_jarvis.py" to start Jarvis
2. OR run from terminal: python run_jarvis.py

FEATURES:
- Emergency AI (offline mode)
- Self-healing system
- Data limit manager
- Background service
- Voice commands with Android APIs
- Chat interface

REQUIREMENTS:
- Python 3.x
- Android device with Python support
- Permissions: Microphone, Internet, Storage

EMERGENCY CONTACTS:
India: 112 (Emergency), 100 (Police), 101 (Fire), 102 (Ambulance)

GUIDE FILE ACCESS:
- Open settings > Guide Access
- Enter code word to unlock guides.json

Jarvis - Your Personal AI Assistant
"""

            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(readme_content)

            return True
        except Exception as e:
            logger.error(f"Failed to create README: {e}", feature="pen_drive_backup")
            return False

    def _get_folder_size(self, folder_path: str) -> int:
        """Get total size of folder"""
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(folder_path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if os.path.exists(filepath):
                        total_size += os.path.getsize(filepath)
        except Exception:
            pass
        return total_size
