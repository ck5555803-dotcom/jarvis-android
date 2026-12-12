"""
Feature Request Box Module
Allows users to request new features
Part 2 - FEATURE REQUEST BOX + AI AUTO-BUILDER
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from utils.file_manager import file_manager
from config.settings import settings


class FeatureRequestBox:
    """Manages feature requests from users"""

    def __init__(self):
        self.feature_requests_file = "data/feature_requests.json"
        self.requests = []
        self.max_requests = 100

    def load_requests(self) -> List[Dict[str, Any]]:
        """Load all feature requests"""
        return file_manager.load_json_file(self.feature_requests_file)

    def save_requests(self, requests: List[Dict[str, Any]]) -> bool:
        """Save feature requests"""
        return file_manager.save_json_file(self.feature_requests_file, requests)

    def add_feature_request(self, request_text: str, sector: str = "jarvis", category: str = "general") -> Dict[str, Any]:
        """Add a new feature request"""
        try:
            requests = self.load_requests()

            request = {
                "id": len(requests) + 1,
                "request": request_text,
                "sector": sector,  # "jarvis" or "kajal"
                "category": category,
                "status": "pending",
                "ai_ready_format": self._create_ai_ready_format(request_text, sector, category),
                "created_at": datetime.now().isoformat(),
                "processed": False,
                "ram_impact": self._estimate_ram_impact(request_text)
            }

            requests.append(request)

            # Keep only last 100 requests
            if len(requests) > self.max_requests:
                requests = requests[-self.max_requests:]

            self.save_requests(requests)
            self.requests = requests

            # Log to debug log
            logger.info(f"Feature request added: {request_text[:50]}... (Sector: {sector})", feature="feature_request")

            return {
                "success": True,
                "request_id": request['id'],
                "message": "Feature request save ho gaya, main ispe kaam kar raha hun",
                "ai_ready": request['ai_ready_format'],
                "sector": sector
            }
        except Exception as e:
            logger.error(f"Failed to add feature request: {e}", feature="feature_request")
            return {
                "success": False,
                "error": str(e),
                "message": "Feature request save nahi ho paaya"
            }

    def _create_ai_ready_format(self, request_text: str, sector: str, category: str) -> Dict[str, Any]:
        """Create AI-ready format for DeepSeek/Gemini API"""
        return {
            "feature_request": request_text,
            "sector": sector,
            "category": category,
            "platform": "android",
            "language": "python",
            "ram_limit_mb": 5120,  # 5GB RAM
            "requirements": [
                "Lightweight implementation",
                "No heavy libraries",
                "Android compatible",
                "Try-catch everywhere",
                "Hindi error messages"
            ],
            "constraints": [
                "File size < 300 lines per module",
                "No crashes",
                "Works offline",
                "Data limit aware"
            ],
            "timestamp": datetime.now().isoformat()
        }

    def _estimate_ram_impact(self, request_text: str) -> str:
        """Estimate RAM impact of feature"""
        text_lower = request_text.lower()

        if any(word in text_lower for word in ["heavy", "bada", "large", "video", "image", "photo", "music"]):
            return "medium"
        elif any(word in text_lower for word in ["simple", "chhota", "small", "text", "chat", "message"]):
            return "low"
        else:
            return "unknown"

    def get_all_requests(self) -> List[Dict[str, Any]]:
        """Get all feature requests"""
        return self.load_requests()

    def get_pending_requests(self) -> List[Dict[str, Any]]:
        """Get pending feature requests"""
        requests = self.load_requests()
        return [r for r in requests if r.get('status') == 'pending']

    def get_requests_by_sector(self, sector: str) -> List[Dict[str, Any]]:
        """Get requests by sector (jarvis or kajal)"""
        requests = self.load_requests()
        return [r for r in requests if r.get('sector') == sector]

    def mark_request_processed(self, request_id: int, status: str = "processed") -> bool:
        """Mark a request as processed"""
        try:
            requests = self.load_requests()

            for r in requests:
                if r['id'] == request_id:
                    r['status'] = status
                    r['processed_at'] = datetime.now().isoformat()
                    break

            self.save_requests(requests)
            return True
        except Exception as e:
            logger.error(f"Failed to mark request processed: {e}", feature="feature_request")
            return False

    def delete_request(self, request_id: int) -> bool:
        """Delete a feature request"""
        try:
            requests = self.load_requests()
            requests = [r for r in requests if r['id'] != request_id]
            self.save_requests(requests)
            return True
        except Exception as e:
            logger.error(f"Failed to delete request: {e}", feature="feature_request")
            return False

    def get_request_count(self) -> Dict[str, int]:
        """Get count of requests by status"""
        requests = self.load_requests()

        counts = {
            "total": len(requests),
            "pending": 0,
            "processed": 0,
            "jarvis": 0,
            "kajal": 0
        }

        for r in requests:
            if r.get('status') == 'pending':
                counts['pending'] += 1
            elif r.get('status') == 'processed':
                counts['processed'] += 1

            if r.get('sector') == 'jarvis':
                counts['jarvis'] += 1
            elif r.get('sector') == 'kajal':
                counts['kajal'] += 1

        return counts

    def get_ai_ready_requests(self) -> List[Dict[str, Any]]:
        """Get requests in AI-ready format"""
        requests = self.load_requests()
        return [r.get('ai_ready_format', {}) for r in requests if not r.get('processed', False)]

    def clear_processed_requests(self) -> bool:
        """Clear all processed requests"""
        try:
            requests = self.load_requests()
            requests = [r for r in requests if r.get('status') != 'processed']
            self.save_requests(requests)
            return True
        except Exception as e:
            logger.error(f"Failed to clear processed requests: {e}", feature="feature_request")
            return False

    def get_ui_layout(self) -> Dict[str, Any]:
        """Get UI layout for feature request box"""
        return {
            "textbox": {
                "hint": "Mujhe photo wala feature chahiye ya alarm chahiye",
                "multiline": True,
                "min_lines": 3,
                "max_lines": 5
            },
            "button": {
                "text": "Add Feature",
                "enabled": True
            },
            "sectors": [
                {"id": "jarvis", "label": "Jarvis Ke Liye"},
                {"id": "kajal", "label": "Kajal Ke Liye"}
            ],
            "categories": [
                "general", "voice", "chat", "music", "navigation", "emergency", "backup"
            ],
            "message_after_add": "Feature request save ho gaya, main ispe kaam kar raha hun"
        }


# Global feature request box instance
feature_request_box = FeatureRequestBox()