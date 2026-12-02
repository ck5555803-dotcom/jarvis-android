#!/usr/bin/env python3
"""Doomsday Mode - Ultra-low power, printable backup, minimal UI"""
import logging
import json
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class DoomsdayMode:
    """Ultra-low power mode for survival situations"""
    
    def __init__(self, guide_loader, master_folder):
        self.guide_loader = guide_loader
        self.master_folder = master_folder
        self.is_active = False
        
    def activate(self):
        """Activate doomsday mode"""
        self.is_active = True
        logger.info("Doomsday mode activated")
        
        # Reduce UI to minimal
        # Disable non-essential services
        # Enable offline-only mode
        
    def deactivate(self):
        self.is_active = False
        logger.info("Doomsday mode deactivated")
    
    def generate_printable_backup(self, output_path: Path) -> bool:
        """Generate a printable text backup of all guides"""
        try:
            if not self.guide_loader or not self.guide_loader.guides:
                return False
            
            lines = []
            lines.append("=" * 60)
            lines.append("JARVIS SURVIVAL GUIDE - PRINTABLE BACKUP")
            lines.append("=" * 60)
            lines.append("")
            
            for guide in self.guide_loader.guides:
                title = guide.get('title', 'Unknown')
                lines.append(f"\n{'='*40}")
                lines.append(f"## {title}")
                lines.append(f"{'='*40}")
                
                for i, opt in enumerate(guide.get('options', []), 1):
                    lines.append(f"\n{i}. {opt}")
                
                sources = guide.get('sources', [])
                if sources:
                    lines.append(f"\nSources: {', '.join(sources)}")
            
            lines.append("\n" + "=" * 60)
            lines.append("END OF BACKUP")
            lines.append("=" * 60)
            
            output_path.write_text("\n".join(lines), encoding='utf-8')
            logger.info(f"Printable backup generated: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Backup generation failed: {e}")
            return False
    
    def get_essential_info(self) -> str:
        """Get minimal essential survival info"""
        essentials = ["Paani", "Bhukamp", "Baadh", "Aag", "Bijli"]
        result = []
        for title in essentials:
            guide = self.guide_loader.get_guide(title) if self.guide_loader else None
            if guide and guide.get('options'):
                result.append(f"{title}: {guide['options'][0][:100]}...")
        return "\n\n".join(result) if result else "No guides loaded"