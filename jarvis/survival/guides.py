#!/usr/bin/env python3
"""Guide Loader - Load and verify guides.json"""
import json
import logging
import hmac
import hashlib
from pathlib import Path
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class GuideLoader:
    """Loads and manages guides.json (sealed guard file)"""
    
    def __init__(self, guides_path: Path):
        self.guides_path = guides_path
        self.guides: List[Dict] = []
        self.seal: Dict = {}
        self.is_verified = False
        
    def load(self) -> bool:
        """Load guides.json and verify HMAC"""
        if not self.guides_path.exists():
            logger.error(f"guides.json not found: {self.guides_path}")
            return False
        
        try:
            data = json.loads(self.guides_path.read_text(encoding='utf-8'))
            self.seal = data.get('seal', {})
            self.guides = data.get('guides', [])
            
            # Verify HMAC
            salt = self.seal.get('salt', '')
            expected_hmac = self.seal.get('hmac', '')
            content = json.dumps(self.guides, separators=(',', ':'), ensure_ascii=False)
            computed = hmac.new(
                salt.encode(), content.encode('utf-8'), hashlib.sha256
            ).hexdigest()
            
            self.is_verified = (computed == expected_hmac)
            if self.is_verified:
                logger.info(f"guides.json verified: {len(self.guides)} guides loaded")
            else:
                logger.warning("guides.json HMAC verification FAILED")
            return True
        except Exception as e:
            logger.error(f"Failed to load guides: {e}")
            return False
    
    def get_guide(self, title: str) -> Optional[Dict]:
        """Get a specific guide by title"""
        for g in self.guides:
            if g.get('title', '').lower() == title.lower():
                return g
        return None
    
    def search(self, query: str) -> List[Dict]:
        """Search guides by keyword"""
        query_lower = query.lower()
        results = []
        for guide in self.guides:
            keywords = guide.get('keywords', [])
            title = guide.get('title', '').lower()
            if any(kw.lower() in query_lower for kw in keywords) or title in query_lower:
                results.append(guide)
        return results
    
    def get_all_titles(self) -> List[str]:
        return [g.get('title', '') for g in self.guides]