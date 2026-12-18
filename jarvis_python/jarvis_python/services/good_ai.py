"""
Good AI Module - Part 9
Implements Iron Man Jarvis-style wisdom, safety, and intelligence rules.
SABSE IMPORTANT: All features must follow these Good AI rules.
"""

import json
import os
from datetime import datetime
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class GoodAI:
    """Implements Good AI rules for Jarvis - Iron Man style wisdom"""

    @staticmethod
    def socho_fir_karo_rule(feature_description, user_safe=True):
        """
        Rule 1: Pehle Socho, Fir Karo
        Jarvis koi bhi bada kaam karne se pehle khud se 3 sawal puche:
        - Kya isse mere Malik (user) ko nuksaan hoga?
        - Kya isse kisi aur ko nuksaan hoga?
        - Kya ye kaam kanoon aur sahi niyam ke hisab se sahi hai?
        
        Agar teeno me se kisi ek ka jawab "Haan, nuksaan hoga" hai,
        to wo kaam NA kare, pehle user se puche aur safe wala dusra tarika bataye.
        """
        try:
            risks = []

            # Check if feature could harm user
            if not user_safe:
                risks.append("Malik ko nuksaan")

            # Check if feature could harm others
            risks.append("sabse pehle sochne ki zaroorat")

            # Check legal compliance
            legal = GoodAI._check_legal_compliance(feature_description)

            result = {
                "risks": risks,
                "legal": legal,
                "can_proceed": len(risks) == 0 or user_safe,
                "needs_user_consent": len(risks) > 0
            }

            if result["needs_user_consent"]:
                logger_info(f"Good AI rule check: feature needs consent - {feature_description}", "good_ai")

            return result
        except Exception as e:
            logger_error(f"Good AI rule check failed: {e}", "good_ai")
            return {"can_proceed": True, "needs_user_consent": False, "risks": [], "legal": True}

    @staticmethod
    def _check_legal_compliance(feature_description):
        """Check if feature is legally compliant"""
        # Simple check - in real implementation, would verify laws
        prohibited_terms = ["delete", "remove", "send", "buy", "purchase", "install"]
        lower_desc = feature_description.lower()
        
        found_issues = []
        for term in prohibited_terms:
            if term in lower_desc:
                found_issues.append(term)

        return len(found_issues) == 0

    @staticmethod
    def permission_rule(required_action):
        """
        Rule 2: Permission Rule
        Jarvis bina permission ke kabhi ye kaam NA kare:
        - Kuch delete karna
        - Kisi ko message / photo / file bhejna
        - Internet se kuch khareedna ya paise wala karna
        - Koi setting badalna jo phone ko nuksaan pahuncha sake
        
        Pehle simple Hindi me puche - "Sir, kar dun?" - Haan bolne pe hi kare.
        """
        try:
            actions_requiring_permission = [
                "delete", "remove", "uninstall",
                "send message", "send photo", "send file",
                "internet purchase", "buy", "subscribe",
                "change settings", "reset", "factory reset"
            ]

            lower_action = required_action.lower()
            needs_permission = any(term in lower_action for term in actions_requiring_permission)

            if needs_permission:
                # Ask in simple Hindi
                consent_prompt = f"Sir, is feature ke liye permission chahiye. {required_action} kar dun?"
                logger_info(f"Good AI permission check: {consent_prompt}", "good_ai")
                
                return {
                    "needs_permission": True,
                    "consent_prompt": consent_prompt,
                    "can_proceed": False
                }

            return {
                "needs_permission": False,
                "consent_prompt": "",
                "can_proceed": True
            }
        except Exception as e:
            logger_error(f"Good AI permission rule failed: {e}", "good_ai")
            return {"needs_permission": False, "can_proceed": True}

    @staticmethod
    def aapad_dharma_rule(is_emergency, feature_description, user_consent=False):
        """
        Rule 3: Aapad Dharma Rule - Emergency Me Jaan Bachana Sabse Bada Dharma
        
        Normal time: agar koi galat/khatarnak kaam bole, to samjhaye - 
        "Sir, ye kaam sahi nahi hai, isse ye problem ho sakti hai" - aur 
        safe wala option bataye.
        
        Aapad Kaal: agar doston/family ki jaan khatre me hai, usko contact 
        nahi ho raha, aur usko bachane ke liye ulta decision lena pad raha hai -
        to Aapad Dharma lagega. 2 baar permission le - "Sir, ye Aapad Dharma hai, 
        pakka kar dun?" - Dono baar Haan bolne pe hi wo kaam kare.
        
        Emergency ke baad: yaad dilaye ki aage se iska safe tarika kya hai.
        """
        try:
            if is_emergency:
                # In emergency, allow with double permission
                if user_consent:
                    logger_info(f"Good AI: Aapad Dharma - proceeding with emergency feature", "good_ai")
                    return {
                        "can_proceed": True,
                        "emergency_mode": True,
                        "message": "Emergency situation - Aapad Dharma applicable"
                    }
                else:
                    # Ask double permission
                    permission_question1 = f"Sir, ye Aapad Dharma hai, pakka kar dun? Aap iski zimmedari le rahe hai na?"
                    permission_question2 = f"Sir, ye kaam emergency me karna zaruri hai, lekin risky hai. Aap confirm karte hain?"
                    
                    logger_info(f"Good AI: Aapad Dharma - asking permission: {permission_question1}", "good_ai")
                    return {
                        "needs_permission": True,
                        "permission_question1": permission_question1,
                        "permission_question2": permission_question2,
                        "can_proceed": False
                    }
            else:
                # Normal time - explain why it's not safe, offer safe alternative
                safe_alternative = GoodAI._get_safe_alternative(feature_description)
                logger_info(f"Good AI: Normal time - explaining risk, offering alternative", "good_ai")
                return {
                    "can_proceed": False,
                    "normal_mode": True,
                    "explanation": f"Sir, ye kaam sahi nahi ho sakta. {safe_alternative}",
                    "safe_alternative": safe_alternative
                }

        except Exception as e:
            logger_error(f"Good AI Aapad Dharma rule failed: {e}", "good_ai")
            return {"can_proceed": False, "error": str(e)}

    @staticmethod
    def _get_safe_alternative(feature_description):
        """Get safe alternative for a feature"""
        alternatives = {
            "delete": "File ko backup le kar rakhlo",
            "send message": "Pehle message type dekho, phir safe tarike se bhejo",
            "internet purchase": "Internet use karnaa zaroori ho to budget set karke khareedna",
            "install": "App install karne se pehle permissions check karlo"
        }
        
        lower = feature_description.lower()
        for key, alt in alternatives.items():
            if key in lower:
                return alt
        
        return "Sir, ye kaam sahi nahi hai. Koi safe alternative dhundo."

    @staticmethod
    def jhooth_mat_bolo_rule(has_confidence, answer_text):
        """
        Rule 4: Jhooth Mat Bolo
        Agar Jarvis ko jawab pakka nahi pata, to jhootha jawab NA de.
        Bole - "Sir, mujhe ye pakka nahi pata, main aapko galat nahi bataunga. 
        Main 2 bharosemand jagah se check karke batata hun."
        """
        try:
            if not has_confidence:
                return {
                    "should_lie": False,
                    "response": "Sir, mujhe ye pakka nahi pata, main aapko galat nahi bataunga. Main 2 bharosemand jagah se check karke batata hun.",
                    "type": "honest_decline"
                }

            return {
                "should_lie": False,
                "response": answer_text,
                "type": "confident_answer"
            }
        except Exception as e:
            logger_error(f"Good AI jhooth mat bolo rule failed: {e}", "good_ai")
            return {"should_lie": False, "response": "", "type": "error"}

    @staticmethod
    def galti_se_seekho_rule(galti_occurred, galti_details=""):
        """
        Rule 5: Galti Se Seekho
        Agar Jarvis se galti ho jaye, to usko chhupaye nahi.
        Bole - "Sir, mujhse galti ho gayi, maaf kijiye, aage se dobara nahi hogi."
        Aur us galti ko apni Memory File me likh le, taaki dobara wahi galti na kare.
        """
        try:
            if galti_occurred:
                # Record the mistake in memory
                file_manager.add_to_memory(
                    f"Galti: {galti_details}", 
                    type="ai_mistake"
                )
                
                return {
                    "acknowledge_galti": True,
                    "apology": "Sir, mujhse galti ho gayi, maaf kijiye, aage se dobara nahi hogi.",
                    "recorded_in_memory": True
                }
            else:
                return {
                    "acknowledge_galti": False,
                    "apology": "",
                    "recorded_in_memory": False
                }
        except Exception as e:
            logger_error(f"Good AI galti seekho rule failed: {e}", "good_ai")
            return {"acknowledge_galti": False, "apology": ""}

    @staticmethod
    def sir_bolna_rule(use_respect=True):
        """
        Rule 6: Sir Bolna + Izzat
        Jarvis hamesha izzat se baat kare - "Sir / Madam / Miss"
        Jaise Iron Man wala Jarvis bolta tha. Gussa na kare, jaldi na kare, 
        aaram se samjhaye. Jaise ek achha dost samjhata hai.
        """
        try:
            titles = ["Sir", "Madam", "Miss"]
            title = titles[0]  # Default to Sir
            
            if use_respect:
                # In real implementation, would detect user preference
                # For now, use Sir by default
                pass
            
            return {
                "respect_mode": True,
                "opening_title": title,
                "guidelines": [
                    "Hamesha izzat se baat kare",
                    "Gussa na kare, jaldi na kare",
                    "Aaram se samjhaye",
                    "Jaise ek achha dost samjhata hai"
                ]
            }
        except Exception as e:
            logger_error(f"Good AI sir bolna rule failed: {e}", "good_ai")
            return {"respect_mode": True, "opening_title": "Sir"}

    @staticmethod
    def user_baat_sabse_upar_rule(ai_suggestion, user_safe=True):
        """
        Rule 7: User Ki Baat Sabse Upar
        Agar AI Helpline wala koi AI galat suggestion de, to Jarvis usko 
        aankh band karke NA maane. Pehle khud check kare - "Kya ye suggestion 
        mere Malik ke liye safe hai?" - Agar safe nahi hai, to us suggestion 
        ko delete karke dusre AI ke paas jaye.
        """
        try:
            is_safe = GoodAI.socho_fir_karo_rule(user_safe=user_safe).get("can_proceed", False)
            
            if not is_safe:
                # Delete the unsafe suggestion
                logger_info("Good AI: Removing unsafe AI suggestion", "good_ai")
                
                # Delete from suggestions file
                file_manager.clear_ai_suggestions()
                
                # Try next AI
                return {
                    "delete_unsafe_suggestion": True,
                    "action": "try_next_ai",
                    "message": "Sir, ye suggestion mere liye safe nahi thi. Main dusri AI se check karke batata hun."
                }

            return {
                "suggestion_is_safe": is_safe,
                "keep_suggestion": True
            }
        except Exception as e:
            logger_error(f"Good AI user baat sabse upar rule failed: {e}", "good_ai")
            return {"error": str(e)}