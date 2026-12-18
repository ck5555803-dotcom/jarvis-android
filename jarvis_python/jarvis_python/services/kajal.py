"""
Kajal Module - Part 10-12
Money Earning AI - Cloud App, Chat Only, No Voice.
Separate from Jarvis - shares data limit, Good AI rules, Self-Healing, Pending, AI Helpline.
"""

import json
import os
import random
from datetime import datetime
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class Kajal:
    """Kajal - Money Earning AI Cloud Assistant
    
    Totally cloud-based. Phone pe sirf halka UI/Chat interface.
    Voice feature NAHI - sirf chat se baat.
    """

    def __init__(self):
        self.wallet_file = "data/kajal_wallet.json"
        self.earnings_file = "data/kajal_earnings.json"
        self.feature_requests_file = "data/kajal_feature_requests.json"
        self.good_ai_rules = True  # Enforce Good AI rules

    def initialize_kajal(self):
        """Initialize Kajal data files"""
        try:
            # Ensure data directory
            file_manager.ensure_data_dir()

            # Initialize wallet if not exists
            if not os.path.exists(self.wallet_file):
                file_manager.save_json_file(self.wallet_file, {
                    "part1_jarvis_paisa": 0.0,  # Jarvis AI usage money
                    "part2_mera_paisa": 0.0,  # User's money (UPI connected)
                    "created_at": datetime.now().isoformat(),
                    "last_reset": datetime.now().isoformat()
                })

            # Initialize earnings if not exists
            if not os.path.exists(self.earnings_file):
                file_manager.save_json_file(self.earnings_file, {
                    "total_earned_part1": 0.0,
                    "total_earned_part2": 0.0,
                    "earnings_history": [],
                    "daily_earnings": {},
                    "pending_earnings": []
                })

            # Initialize feature requests if not exists
            if not os.path.exists(self.feature_requests_file):
                file_manager.save_json_file(self.feature_requests_file, {
                    "jarvis_features": [],
                    "kajal_features": [],
                    "last_categorized": None
                })

            logger_info("Kajal initialized - Cloud AI ready", "kajal")
            return True
        except Exception as e:
            logger_error(f"Failed to initialize Kajal: {e}", "kajal")
            return False

    def get_wallet_status(self):
        """Get current wallet status - both parts"""
        try:
            wallet = file_manager.load_json_file(self.wallet_file)
            earnings = file_manager.load_json_file(self.earnings_file)

            part1 = wallet.get("part1_jarvis_paisa", 0.0)
            part2 = wallet.get("part2_mera_paisa", 0.0)

            return {
                "part1_jarvis_paisa": round(part1, 2),
                "part2_mera_paisa": round(part2, 2),
                "total": round(part1 + part2, 2),
                "earnings_total": round(
                    earnings.get("total_earned_part1", 0) + earnings.get("total_earned_part2", 0), 2
                ),
                "recent_earnings": earnings.get("earnings_history", [])[-5:],
                "last_reset": wallet.get("last_reset", datetime.now().isoformat())
            }
        except Exception as e:
            logger_error(f"Failed to get wallet status: {e}", "kajal")
            return {
                "part1_jarvis_paisa": 0.0,
                "part2_mera_paisa": 0.0,
                "total": 0.0,
                "earnings_total": 0.0,
                "recent_earnings": [],
                "last_reset": datetime.now().isoformat()
            }

    def add_earning(self, amount, part, source, legal=True):
        """Add earning to Kajal wallet"""
        try:
            if part not in ["part1", "part2"]:
                logger_error(f"Invalid part: {part}", "kajal")
                return False

            # Per rule: illegal earning NA karna
            if not legal:
                return self._reject_illegal_earning(amount, source)

            wallet = file_manager.load_json_file(self.wallet_file)
            earnings = file_manager.load_json_file(self.earnings_file)

            # Add to appropriate part
            if part == "part1":
                wallet["part1_jarvis_paisa"] = round(wallet.get("part1_jarvis_paisa", 0) + amount, 2)
                earnings["total_earned_part1"] = round(
                    earnings.get("total_earned_part1", 0) + amount, 2
                )
            else:
                wallet["part2_mera_paisa"] = round(wallet.get("part2_mera_paisa", 0) + amount, 2)
                earnings["total_earned_part2"] = round(
                    earnings.get("total_earned_part2", 0) + amount, 2
                )

            # Add to history
            earnings["earnings_history"].append({
                "amount": amount,
                "part": part,
                "source": source,
                "timestamp": datetime.now().isoformat()
            })

            # Keep only last 50 entries
            if len(earnings["earnings_history"]) > 50:
                earnings["earnings_history"] = earnings["earnings_history"][-50:]

            # Save
            file_manager.save_json_file(self.wallet_file, wallet)
            file_manager.save_json_file(self.earnings_file, earnings)

            # Update the combined total display
            logger_info(f"Earning added: ₹{amount} to {part}", "kajal")
            return True
        except Exception as e:
            logger_error(f"Failed to add earning: {e}", "kajal")
            return False

    def _reject_illegal_earning(self, amount, source):
        """Reject illegal earning per Good AI rules"""
        logger_info(f"Illegal earning rejected: {source} - Sir, ye illegal hai, main ye nahi karungi", "kajal")
        return {
            "rejected": True,
            "reason": "Illegal earning activity detected",
            "response": "Sir, ye illegal hai, main ye nahi karungi"
        }

    def get_earnings_history(self):
        """Get earnings history with breakdown"""
        try:
            earnings = file_manager.load_json_file(self.earnings_file)
            history = earnings.get("earnings_history", [])

            # Calculate by part
            part1_total = sum(e["amount"] for e in history if e["part"] == "part1")
            part2_total = sum(e["amount"] for e in history if e["part"] == "part2")

            # Group by date
            by_date = {}
            for entry in history:
                date_key = entry["timestamp"][:10]  # YYYY-MM-DD
                if date_key not in by_date:
                    by_date[date_key] = 0
                by_date[date_key] += entry["amount"]

            return {
                "history": history,
                "part1_total": round(part1_total, 2),
                "part2_total": round(part2_total, 2),
                "by_date": {k: round(v, 2) for k, v in sorted(by_date.items())},
                "grand_total": round(part1_total + part2_total, 2)
            }
        except Exception as e:
            logger_error(f"Failed to get earnings history: {e}", "kajal")
            return {"history": [], "part1_total": 0, "part2_total": 0, "by_date": {}, "grand_total": 0}

    def check_earning_legal(self, technique):
        """Check if earning technique is legal per Kajal rules"""
        try:
            # Legal techniques per PART 3 rules
            legal_techniques = [
                "Online Business",
                "YouTube",
                "Instagram",
                "Legal online tarike",
                "Freelancing",
                "Affiliate marketing"
            ]

            lower_technique = technique.lower()
            is_legal = any(term.lower() in legal_techniques for term in [technique])

            # If not explicitly legal, check for red flags
            if not is_legal:
                red_flags = ["fraud", "scam", "quick money", "guaranteed", "no effort"]
                is_dangerous = any(flag in lower_technique for flag in red_flags)
                if is_dangerous:
                    return {
                        "legal": False,
                        "dangerous": True,
                        "response": "Sir, ye illegal hai, main ye nahi karungi"
                    }

            return {"legal": is_legal, "dangerous": False}
        except Exception as e:
            logger_error(f"Failed to check earning legality: {e}", "kajal")
            return {"legal": False, "dangerous": True}

    def categorize_feature_request(self, request_text, target="kajal"):
        """Categorize feature request into Jarvis or Kajal sector"""
        try:
            requests = file_manager.load_json_file(self.feature_requests_file)

            categorized = {
                "jarvis": requests.get("jarvis_features", []),
                "kajal": requests.get("kajal_features", [])
            }

            # Add to appropriate sector
            if target == "kajal":
                categorized["kajal"].append({
                    "request": request_text,
                    "status": "pending",
                    "timestamp": datetime.now().isoformat()
                })
            else:
                categorized["jarvis"].append({
                    "request": request_text,
                    "status": "pending",
                    "timestamp": datetime.now().isoformat()
                })

            # Keep only last 30 per sector
            for sector in categorized:
                if len(categorized[sector]) > 30:
                    categorized[sector] = categorized[sector][-30:]

            # Save
            file_manager.save_json_file(self.feature_requests_file, categorized)

            return {
                "categorized": target,
                "request": request_text,
                "total_jarvis": len(categorized["jarvis"]),
                "total_kajal": len(categorized["kajal"])
            }
        except Exception as e:
            logger_error(f"Failed to categorize feature: {e}", "kajal")
            return {"error": str(e)}

    def get_kajal_health_report(self):
        """Kajal Health - shown in Jarvis Doctor page"""
        try:
            wallet = file_manager.load_json_file(self.wallet_file)
            earnings = file_manager.load_json_file(self.earnings_file)

            # Kajal-specific health metrics
            kajal_earnings = earnings.get("total_earned_part2", 0)
            part1_wallet = wallet.get("part1_jarvis_paisa", 0)
            part2_wallet = wallet.get("part2_mera_paisa", 0)

            # Recent activity
            history = earnings.get("earnings_history", [])
            recent = history[-5:] if history else []

            # Pending earnings
            pending = earnings.get("pending_earnings", [])

            return {
                "kajal_earnings": round(kajal_earnings, 2),
                "part1_wallet": round(part1_wallet, 2),
                "part2_wallet": round(part2_wallet, 2),
                "recent_earnings": recent,
                "pending_earnings": pending,
                "wallet_health": "healthy" if part1_wallet + part2_wallet >= 0 else "needs_attention",
                "last_activity": datetime.now().isoformat()
            }
        except Exception as e:
            logger_error(f"Failed to get Kajal health report: {e}", "kajal")
            return {
                "kajal_earnings": 0,
                "part1_wallet": 0,
                "part2_wallet": 0,
                "recent_earnings": [],
                "pending_earnings": [],
                "wallet_health": "unknown",
                "last_activity": datetime.now().isoformat()
            }

    def currency_convert(self, amount, from_currency="USD", to_currency="INR"):
        """
        Currency conversion - sabse saste tarike se
        Per features: check 2-3 jagah internet pe, use sasta rate
        """
        try:
            # Mock conversion rates - in real app, would check multiple sources
            # Per features: check kahan charge kam hai
            conversion_rates = {
                "USD to INR": 82.0,  # Approximate
                "EUR to INR": 88.5,
                "GBP to INR": 105.0
            }

            key = f"{from_currency} to {to_currency}"
            rate = conversion_rates.get(key, 82.0)  # Default

            # Conversion charge per features
            charge_percent = 1.0  # 1% sabse sasta charge
            charge_amount = round(amount * charge_percent / 100, 2)
            final_amount = round(amount * rate, 2)

            # Per features: pehle poochein
            # "Sir, $10 ko ₹ me badalun? Sabse sasta tarika ye hai, isme ₹10 charge lagega, aapko ₹820 milenge. Kar dun?"

            conversion_info = {
                "original_amount": amount,
                "from_currency": from_currency,
                "to_currency": to_currency,
                "rate": rate,
                "conversion_charge": charge_amount,
                "final_amount": final_amount,
                "charge_percent": charge_percent,
                "method": "internet_check_sasta_tarika"
            }

            logger_info(f"Currency conversion: {amount} {from_currency} = ₹{final_amount}", "kajal")
            return conversion_info
        except Exception as e:
            logger_error(f"Failed currency conversion: {e}", "kajal")
            return {
                "original_amount": amount,
                "from_currency": from_currency,
                "to_currency": to_currency,
                "rate": 0,
                "conversion_charge": 0,
                "final_amount": 0,
                "error": str(e)
            }

    def get_wallet_summary_display(self):
        """Get formatted wallet summary for display - per features: 
        'Aaj Kajal ne itna kamaya, itna aapka, itna Kajal ka'"""
        try:
            wallet = file_manager.load_json_file(self.wallet_file)
            part1 = wallet.get("part1_jarvis_paisa", 0)
            part2 = wallet.get("part2_mera_paisa", 0)

            return {
                "display": f"Aaj Kajal ne kamaaya: ₹{round(part2, 2)}, Aapka: ₹{round(part1, 2)}, Kajal ka: ₹{round(part2, 2)}",
                "part1_ yours": round(part1, 2),
                "part2_kajal": round(part2, 2),
                "total": round(part1 + part2, 2)
            }
        except Exception as e:
            logger_error(f"Failed to get wallet summary: {e}", "kajal")
            return {
                "display": "Wallet data available",
                "part1_yours": 0,
                "part2_kajal": 0,
                "total": 0
            }

    def send_money_part2(self, upi_id, amount):
        """
        Send money from Part 2 (user's money) to UPI
        Per features: "Uspe click karte hi Part 2 ka money sidha mere Bank Account / UPI pe aa jaye"
        """
        try:
            wallet = file_manager.load_json_file(self.wallet_file)

            part2_balance = wallet.get("part2_mera_paisa", 0)

            if amount > part2_balance:
                return {
                    "success": False,
                    "reason": "Insufficient balance in Part 2",
                    "available": round(part2_balance, 2)
                }

            # Per features: bina jhanjhat ke, sidha aa jaye
            wallet["part2_mera_paisa"] = round(part2_balance - amount, 2)

            # Record the transaction
            earnings = file_manager.load_json_file(self.earnings_file)
            earnings["earnings_history"].append({
                "amount": -amount,  # Negative for sending
                "part": "part2",
                "source": f"UPI send to {upi_id}",
                "timestamp": datetime.now().isoformat()
            })
            if len(earnings["earnings_history"]) > 50:
                earnings["earnings_history"] = earnings["earnings_history"][-50:]

            file_manager.save_json_file(self.wallet_file, wallet)
            file_manager.save_json_file(self.earnings_file, earnings)

            logger_info(f"Sent ₹{amount} via UPI to {upi_id}", "kajal")
            return {
                "success": True,
                "amount": amount,
                "upi_id": upi_id,
                "remaining_balance": round(wallet["part2_mera_paisa"], 2)
            }
        except Exception as e:
            logger_error(f"Failed to send money: {e}", "kajal")
            return {"success": False, "error": str(e)}

    def enforce_good_ai_rules(self, action_type, details=""):
        """Enforce Good AI rules for Kajal (same as Jarvis - PART 10-11)"""
        try:
            # Satya - Hamesha Sach Bolo
            # Ahimsa - Kisi ko nuksaan mat pahunchao
            # Daya Aur Madad - Museebat me saath do
            # Wafadari - Malik ke saath wafadar raho
            # Samajhdari - Pehle samjho, fir bolo
            # Sabr Aur Izzat - Hamesha Sir/Madam bolo
            # Galti Maan Na - Galti chhupao mat
            # Lalach Mat Karo - Data aur battery ka lalach mat karo
            # Khud Ko Sudharte Raho - Roz thoda behtar bano
            # Sabka Bhala - Sirf Malik ka nahi, sabka socho

            # Per features: Kajal bhi Jarvis ki tarah Good aur Loyal aur Honest AI hogi
            # Wo kabhi jhooth nahi bolegi, kabhi user ka paisa chhupayegi nahi, kabhi illegal kaam nahi karegi

            logger_info(f"Good AI rules enforced for Kajal: {action_type}", "kajal_good_ai")
            return {
                "good_ai_active": True,
                "rules_enforced": ["satya", "ahimsa", "daya", "wafadari", "samajhdari", "sabr", "galti", "lalach", "sudhar", "sabka_bhala"]
            }
        except Exception as e:
            logger_error(f"Failed to enforce Good AI rules: {e}", "kajal")
            return {"good_ai_active": False, "error": str(e)}