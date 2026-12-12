"""
Kajal Cloud Earning AI
Cloud backend integration, wallet with UPI/currency conversion
Part of feature: Kajal Cloud Earning AI (Phase 12)
"""

import json
import os
import time
from typing import Dict, Any, List, Optional
from utils.logger import logger
from config.settings import settings


class KajalCloud:
    """Kajal cloud earning and wallet system."""

    WALLET_FILE = "data/kajal_wallet.json"
    CURRENCY_CONVERSION_FILE = "data/currency_rates.json"

    def __init__(self):
        self.wallet_path = os.path.join(settings.get("data_dir", "data"), "kajal_wallet.json")
        self.rates_path = os.path.join(settings.get("data_dir", "data"), "currency_rates.json")
        self._ensure_files()
        self.balance = 0.0
        self.exchange_rates = {"USD": 1.0, "INR": 74.5, "EUR": 0.85}

    def _ensure_files(self) -> None:
        """Ensure wallet and rates files exist"""
        os.makedirs(os.path.dirname(self.wallet_path), exist_ok=True)
        if not os.path.exists(self.wallet_path):
            with open(self.wallet_path, "w", encoding="utf-8") as f:
                json.dump({"balance": 0, "earnings": [], "upis": []}, f, ensure_ascii=False)
        if not os.path.exists(self.rates_path):
            with open(self.rates_path, "w", encoding="utf-8") as f:
                json.dump({"rates": self.exchange_rates, "last_updated": time.time()}, f, ensure_ascii=False)
        self._load()

    def _load(self) -> None:
        """Load wallet and rates"""
        try:
            with open(self.wallet_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.balance = data.get("balance", 0)
                self.earnings = data.get("earnings", [])
                self.upis = data.get("upis", [])
        except Exception as e:
            logger.error(f"Failed to load wallet: {e}", feature="kajal_cloud")
            self.balance = 0
            self.earnings = []
            self.upis = []
        
        try:
            with open(self.rates_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.exchange_rates = data.get("rates", self.exchange_rates)
                self.last_updated = data.get("last_updated", time.time())
        except Exception as e:
            logger.error(f"Failed to load rates: {e}", feature="kajal_cloud")
            self.exchange_rates = {"USD": 1.0, "INR": 74.5, "EUR": 0.85}
            self.last_updated = time.time()

    def _save(self) -> None:
        """Save wallet and rates"""
        try:
            os.makedirs(os.path.dirname(self.wallet_path), exist_ok=True)
            with open(self.wallet_path, "w", encoding="utf-8") as f:
                json.dump({
                    "balance": self.balance,
                    "earnings": self.earnings,
                    "upis": self.upis
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save wallet: {e}", feature="kajal_cloud")
        
        try:
            os.makedirs(os.path.dirname(self.rates_path), exist_ok=True)
            with open(self.rates_path, "w", encoding="utf-8") as f:
                json.dump({
                    "rates": self.exchange_rates,
                    "last_updated": self.last_updated
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save rates: {e}", feature="kajal_cloud")

    def earn_points(self, points: int, source: str = "activity") -> Dict[str, Any]:
        """Earn points from activity (watched ad, completed task, etc.)"""
        try:
            old_balance = self.balance
            self.balance += points
            self.earnings.append({
                "points": points,
                "source": source,
                "timestamp": time.time(),
                "balance_after": self.balance
            })
            self._save()
            return {
                "success": True,
                "points_earned": points,
                "old_balance": old_balance,
                "new_balance": self.balance,
                "message": f"Earned {points} points"
            }
        except Exception as e:
            logger.error(f"Failed to earn points: {e}", feature="kajal_cloud")
            return {
                "success": False,
                "error": str(e),
                "message": "Points earn fail"
            }

    def redeem_uupi(self, upi_id: str, amount: float) -> Dict[str, Any]:
        """Redeem points via UPI"""
        try:
            if amount > self.balance:
                return {
                    "success": False,
                    "message": "Insufficient balance"
                }
            
            # Convert points to currency (1 point = 0.01 USD as example)
            usd_amount = amount * 0.01
            inr_amount = usd_amount * self.exchange_rates.get("USD", 1.0) * self.exchange_rates.get("INR", 74.5)
            
            # Deduct balance
            self.balance -= amount
            self.earnings.append({
                "type": "redeem",
                "upi_id": upi_id,
                "amount": amount,
                "usd_amount": usd_amount,
                "inr_amount": inr_amount,
                "timestamp": time.time(),
                "balance_after": self.balance
            })
            self._save()
            
            return {
                "success": True,
                "upi_id": upi_id,
                "amount": amount,
                "usd_amount": round(usd_amount, 2),
                "inr_amount": round(inr_amount, 2),
                "message": f"Redeemed via UPI {upi_id}"
            }
        except Exception as e:
            logger.error(f"Failed to redeem UPI: {e}", feature="kajal_cloud")
            return {
                "success": False,
                "error": str(e),
                "message": "UPI redemption fail"
            }

    def add_upi(self, upi_id: str, name: str = "") -> Dict[str, Any]:
        """Add UPI ID to wallet"""
        try:
            if not upi_id:
                return {"success": False, "message": "UPI ID required"}
            
            # Check if already exists
            for upi in self.upis:
                if upi["upi_id"] == upi_id:
                    return {
                        "success": False,
                        "message": "UPI ID already exists"
                    }
            
            self.upis.append({
                "upi_id": upi_id,
                "name": name or upi_id,
                "added_at": time.time()
            })
            self._save()
            return {
                "success": True,
                "upi_id": upi_id,
                "name": name or upi_id,
                "message": "UPI ID added"
            }
        except Exception as e:
            logger.error(f"Failed to add UPI: {e}", feature="kajal_cloud")
            return {
                "success": False,
                "error": str(e),
                "message": "Add UPI fail"
            }

    def convert_currency(self, amount: float, from_cur: str, to_cur: str) -> Dict[str, Any]:
        """Convert between currencies"""
        try:
            # Get rates
            usd_per_cur = self.exchange_rates.get(from_cur, 1.0)
            target_rate = self.exchange_rates.get(to_cur, 1.0)
            
            # Convert: amount / usd_per_cur * target_rate
            result = amount / usd_per_cur * target_rate
            
            return {
                "success": True,
                "amount": amount,
                "from": from_cur,
                "to": to_cur,
                "result": round(result, 2),
                "message": f"{amount} {from_cur} = {round(result, 2)} {to_cur}"
            }
        except Exception as e:
            logger.error(f"Currency conversion error: {e}", feature="kajal_cloud")
            return {
                "success": False,
                "error": str(e),
                "message": "Currency convert fail"
            }

    def get_wallet_status(self) -> Dict[str, Any]:
        """Get current wallet status"""
        return {
            "balance": self.balance,
            "earnings_count": len(self.earnings),
            "upis": [u["upi_id"] for u in self.upis],
            "exchange_rates": self.exchange_rates,
            "last_updated": time.strftime("%Y-%m-%d %H:%M", time.localtime(self.last_updated))
        }


# Global kajal cloud instance
kajal_cloud = KajalCloud()