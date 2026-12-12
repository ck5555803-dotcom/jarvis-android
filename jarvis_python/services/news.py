"""
News & Emergency Alerts Module
News and government emergency alerts
Part of feature: News Aur Sarkari Emergency Alerts (feature 18)
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import logger
from config.settings import settings
from config.data_limits import data_limit_manager


class NewsAlerts:
    """Manages news and emergency alerts"""

    def __init__(self):
        self.news_enabled = True
        self.emergency_alerts_enabled = True
        self.news_sources = [
            "https://sarkari.gov.in",
            "https://www.ndma.gov.in",
            "https://www.redcross.org",
            "https://www.who.int"
        ]
        self.emergency_alerts = []
        self.news_articles = []
        self.last_update = None
        self.alert_categories = [
            "natural_disaster",
            "health_emergency",
            "security",
            "weather",
            "government"
        ]

    def enable_news(self) -> bool:
        """Enable news"""
        try:
            self.news_enabled = True
            return True
        except Exception as e:
            logger.error(f"Failed to enable news: {e}", feature="news_alerts")
            return False

    def disable_news(self) -> bool:
        """Disable news"""
        try:
            self.news_enabled = False
            return True
        except Exception as e:
            logger.error(f"Failed to disable news: {e}", feature="news_alerts")
            return False

    def enable_emergency_alerts(self) -> bool:
        """Enable emergency alerts"""
        try:
            self.emergency_alerts_enabled = True
            return True
        except Exception as e:
            logger.error(f"Failed to enable emergency alerts: {e}", feature="news_alerts")
            return False

    def disable_emergency_alerts(self) -> bool:
        """Disable emergency alerts"""
        try:
            self.emergency_alerts_enabled = False
            return True
        except Exception as e:
            logger.error(f"Failed to disable emergency alerts: {e}", feature="news_alerts")
            return False

    def fetch_news(self, category: str = None, limit: int = 10) -> Dict[str, Any]:
        """Fetch news articles"""
        try:
            # Check data limit
            if data_limit_manager.should_pause():
                return {
                    "success": False,
                    "error": "Data limit exceeded",
                    "articles": []
                }

            # In real implementation, this would fetch from news sources
            # For now, simulate news data
            articles = [
                {
                    "title": "Sarkari Emergency Alert: Flood Warning",
                    "summary": "Purbi Rajya me bade paani ki chetavni. Log uchh sthan par jayein.",
                    "source": "sarkari.gov.in",
                    "category": "weather",
                    "timestamp": datetime.now().isoformat(),
                    "urgent": True
                },
                {
                    "title": "Health Advisory: Seasonal Flu",
                    "summary": "Mausmi flu se bachne ke liye vaccine lagwayein.",
                    "source": "who.int",
                    "category": "health_emergency",
                    "timestamp": datetime.now().isoformat(),
                    "urgent": False
                },
                {
                    "title": "NDMA: Earthquake Preparedness",
                    "summary": "Bhukamp ke liye taiyari karein. Emergency kit taiyar rakhein.",
                    "source": "ndma.gov.in",
                    "category": "natural_disaster",
                    "timestamp": datetime.now().isoformat(),
                    "urgent": False
                }
            ]

            # Filter by category if specified
            if category:
                articles = [a for a in articles if a.get('category') == category]

            # Limit results
            articles = articles[:limit]

            # Track data usage
            data_limit_manager.track_usage("news_fetch", 0.5)

            self.news_articles = articles
            self.last_update = datetime.now().isoformat()

            logger.info(f"Fetched {len(articles)} news articles", feature="news_alerts")

            return {
                "success": True,
                "articles": articles,
                "count": len(articles),
                "last_update": self.last_update
            }
        except Exception as e:
            logger.error(f"Failed to fetch news: {e}", feature="news_alerts")
            return {
                "success": False,
                "error": str(e),
                "articles": []
            }

    def get_emergency_alerts(self) -> List[Dict[str, Any]]:
        """Get active emergency alerts"""
        try:
            # Filter urgent alerts
            urgent_alerts = [
                a for a in self.news_articles
                if a.get('urgent', False)
            ]

            # Also check dedicated emergency alerts
            all_alerts = urgent_alerts + self.emergency_alerts

            return all_alerts
        except Exception as e:
            logger.error(f"Failed to get emergency alerts: {e}", feature="news_alerts")
            return []

    def add_emergency_alert(self, title: str, message: str, category: str = "government", urgent: bool = True) -> bool:
        """Add emergency alert"""
        try:
            alert = {
                "title": title,
                "message": message,
                "category": category,
                "urgent": urgent,
                "timestamp": datetime.now().isoformat(),
                "source": "system"
            }

            self.emergency_alerts.append(alert)

            # Keep only last 50 alerts
            if len(self.emergency_alerts) > 50:
                self.emergency_alerts = self.emergency_alerts[-50:]

            logger.info(f"Emergency alert added: {title}", feature="news_alerts")
            return True
        except Exception as e:
            logger.error(f"Failed to add emergency alert: {e}", feature="news_alerts")
            return False

    def get_news_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get news by category"""
        return [a for a in self.news_articles if a.get('category') == category]

    def get_available_categories(self) -> List[str]:
        """Get available news categories"""
        return self.alert_categories

    def is_news_enabled(self) -> bool:
        """Check if news is enabled"""
        return self.news_enabled

    def is_emergency_alerts_enabled(self) -> bool:
        """Check if emergency alerts are enabled"""
        return self.emergency_alerts_enabled

    def get_urgent_alerts(self) -> List[Dict[str, Any]]:
        """Get only urgent alerts"""
        return [
            a for a in self.news_articles + self.emergency_alerts
            if a.get('urgent', False)
        ]

    def mark_alert_read(self, alert_index: int) -> bool:
        """Mark alert as read"""
        try:
            all_alerts = self.news_articles + self.emergency_alerts
            if 0 <= alert_index < len(all_alerts):
                all_alerts[alert_index]['read'] = True
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to mark alert read: {e}", feature="news_alerts")
            return False

    def get_unread_alerts_count(self) -> int:
        """Get count of unread alerts"""
        all_alerts = self.news_articles + self.emergency_alerts
        return sum(1 for a in all_alerts if not a.get('read', False))

    def get_status(self) -> Dict[str, Any]:
        """Get news and alerts status"""
        return {
            "news_enabled": self.news_enabled,
            "emergency_alerts_enabled": self.emergency_alerts_enabled,
            "total_articles": len(self.news_articles),
            "total_alerts": len(self.emergency_alerts),
            "urgent_alerts": len(self.get_urgent_alerts()),
            "unread_alerts": self.get_unread_alerts_count(),
            "last_update": self.last_update,
            "sources": self.news_sources
        }


# Global news alerts instance
news_alerts = NewsAlerts()