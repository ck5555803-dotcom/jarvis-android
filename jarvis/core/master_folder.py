#!/usr/bin/env python3
"""
Master Folder Manager - Handles external /Jarvis_Master/ folder detection and management.
All model/data lives here for 1-folder backup & Bluetooth/Pen-Drive share.
"""

import os
import shutil
import json
import logging
import tempfile
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class MasterFolderManager:
    """Manages the external master folder for Jarvis"""
    
    def __init__(self):
        self.master_path: Optional[Path] = None
        self.models_path: Optional[Path] = None
        self.guides_path: Optional[Path] = None
        self.memory_path: Optional[Path] = None
        self.music_path: Optional[Path] = None
        self.knowledge_path: Optional[Path] = None
        self.config_path: Optional[Path] = None
        self.backups_path: Optional[Path] = None
        
    def initialize(self) -> bool:
        """Detect and initialize master folder"""
        # Try external storage first (SD card / USB OTG)
        external_paths = self._get_external_storage_paths()
        
        for ext_path in external_paths:
            candidate = Path(ext_path) / 'Jarvis_Master'
            if self._create_master_structure(candidate):
                self.master_path = candidate
                break
        
        # Fallback to internal storage
        if not self.master_path:
            internal = Path.home() / 'Jarvis_Master'
            if self._create_master_structure(internal):
                self.master_path = internal
        
        if not self.master_path:
            logger.error("Failed to create/find master folder")
            return False
            
        self._setup_subdirectories()
        self._copy_guides_if_needed()
        logger.info(f"Master folder initialized at: {self.master_path}")
        return True
    
    def _get_external_storage_paths(self) -> list:
        """Get possible external storage paths on Android"""
        paths = []
        # Primary external storage
        if 'ANDROID_STORAGE' in os.environ:
            paths.append(os.environ['ANDROID_STORAGE'])
        # Secondary (SD card)
        if 'SECONDARY_STORAGE' in os.environ:
            paths.append(os.environ['SECONDARY_STORAGE'])
        # Common mount points
        paths.extend([
            '/storage/emulated/0',
            '/sdcard',
            '/mnt/sdcard',
            '/storage/sdcard0',
        ])
        # USB OTG
        for i in range(10):
            paths.append(f'/mnt/media_rw/usb{i}')
            paths.append(f'/storage/usb{i}')
        return [p for p in paths if os.path.exists(p)]
    
    def _create_master_structure(self, path: Path) -> bool:
        """Create master folder structure"""
        try:
            dirs = [
                path / 'models',
                path / 'memory',
                path / 'music',
                path / 'knowledge' / 'survival',
                path / 'knowledge' / 'medical',
                path / 'knowledge' / 'navigation',
                path / 'config',
                path / 'backups',
            ]
            for d in dirs:
                d.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                prefix='.jarvis-write-test-',
                dir=str(path),
            ):
                pass
            return True
        except OSError as e:
            logger.error(f"Failed to create master structure at {path}: {e}")
            return False
    
    def _setup_subdirectories(self):
        """Setup subdirectory references"""
        self.models_path = self.master_path / 'models'
        self.guides_path = self.master_path / 'guides.json'
        self.memory_path = self.master_path / 'memory'
        self.music_path = self.master_path / 'music'
        self.knowledge_path = self.master_path / 'knowledge'
        self.config_path = self.master_path / 'config'
        self.backups_path = self.master_path / 'backups'
    
    def _copy_guides_if_needed(self):
        """Copy guides.json from assets if not present"""
        if not self.guides_path.exists():
            asset_guides = Path(__file__).parent.parent.parent / 'assets' / 'guides.json'
            if asset_guides.exists():
                shutil.copy2(asset_guides, self.guides_path)
                logger.info("Copied guides.json from assets to master folder")
    
    def create_backup(self) -> Optional[Path]:
        """Create zip backup of entire master folder"""
        import zipfile
        from datetime import datetime
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f'Jarvis_Backup_{timestamp}.zip'
        backup_path = self.backups_path / backup_name
        
        try:
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for file_path in self.master_path.rglob('*'):
                    if file_path.is_file() and 'backups' not in file_path.parts:
                        arcname = file_path.relative_to(self.master_path)
                        zf.write(file_path, arcname)
            logger.info(f"Backup created: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return None
    
    def cleanup(self):
        """Cleanup on app exit"""
        pass
    
    @property
    def model_path(self) -> Optional[Path]:
        """Get path to GGUF model"""
        if self.models_path:
            for model_file in self.models_path.glob('*.gguf'):
                return model_file
        return None