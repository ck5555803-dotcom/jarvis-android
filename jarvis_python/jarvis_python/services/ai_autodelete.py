"""
AI Helpline Auto-Delete Module - Part 8
Rules: File hamesha khali rakho, sirf 1 suggestion at a time, auto-delete failed/solved.
"""

import json
import os
from datetime import datetime
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class AIHelplineAutoDelete:
    """Manages AI suggestions auto-deletion per Part 8 rules"""

    def __init__(self):
        self.suggestions_file = "data/ai_suggestions.json"

    def enforce_one_suggestion_rule(self):
        """Rule 1: Ek time pe ek hi suggestion rakho - purani ko jama mat karo"""
        try:
            suggestions = file_manager.load_ai_suggestions()

            # Keep only suggestions that are not completed and are the most recent
            # Rule: only 1 active suggestion at a time
            active = [s for s in suggestions if not s.get('completed', False)]

            if len(active) > 1:
                # Keep only the most recent one
                active.sort(key=lambda x: x.get('timestamp', ''))
                # Delete older ones
                for s in active[:-1]:
                    logger_info(f"Deleting old suggestion: {s.get('ai_name')}", "ai_autodelete")
                # Keep only the last one
                active = [active[-1]]

            # Also remove completed suggestions older than the active one
            all_suggestions = file_manager.load_ai_suggestions()
            cleaned = [s for s in all_suggestions if s.get('completed', False)]

            # Save cleaned list - keep only 1 active + completed ones if needed
            # Per rule: file hamesha limited rakho
            if len(active) > 1:
                active = [active[-1]]

            # Merge: keep 1 active + at most 1 completed (for summary)
            final_list = active[:1]
            completed_list = [s for s in all_suggestions if s.get('completed', False)][:1]
            final_list.extend(completed_list)

            # Save back - limit to 2 entries max (1 active, 1 completed summary)
            file_manager.save_ai_suggestions(final_list)
            return True
        except Exception as e:
            logger_error(f"Failed to enforce one-suggestion rule: {e}", "ai_autodelete")
            return False

    def delete_failed_suggestion(self, ai_name, suggestion_text):
        """
        Rule 2: Fail Hui To Delete - agar AI ka suggestion kaam na kare,
        to usko turant auto-delete kar do.
        """
        try:
            suggestions = file_manager.load_ai_suggestions()

            # Find and remove the failed suggestion
            remaining = []
            deleted = False

            for s in suggestions:
                match = (s.get('ai_name') == ai_name or 
                        s.get('suggestion', '') == suggestion_text)
                if match and not s.get('completed', False):
                    # Auto-delete this failed suggestion
                    logger_info(f"Auto-deleting failed suggestion from {ai_name}", "ai_autodelete")
                    deleted = True
                    # Don't add to remaining - effectively delete it
                else:
                    remaining.append(s)

            # Save remaining suggestions
            file_manager.save_ai_suggestions(remaining)
            return deleted
        except Exception as e:
            logger_error(f"Failed to delete failed suggestion: {e}", "ai_autodelete")
            return False

    def delete_solved_suggestion(self, ai_name, suggestion_text):
        """
        Rule 3: Solve Hui To Delete - jab problem solve ho jaye,
        to us suggestion ko auto-delete kar do aur file khali kar do.
        """
        try:
            suggestions = file_manager.load_ai_suggestions()

            # Find and mark as deleted (remove entirely)
            remaining = []

            for s in suggestions:
                # Remove the solved suggestion
                is_solved = (s.get('ai_name') == ai_name and 
                            s.get('suggestion', '') == suggestion_text and
                            not s.get('completed', False))
                if is_solved:
                    logger_info(f"Auto-deleting solved suggestion from {ai_name}", "ai_autodelete")
                    # Don't add to remaining - delete it
                    continue
                remaining.append(s)

            # Rule 4: Sirf chhota summary rakho - 1-line summary doctor page me
            # Delete all solved suggestions completely, then add 1-line summary
            file_manager.save_ai_suggestions([])  # Clear the file

            # Add 1-line summary to memory/doctor history
            summary = f"Problem solved - {ai_name}"
            file_manager.add_to_memory(summary, type="ai_solved")

            logger_info("Suggestions cleared, 1-line summary saved", "ai_autodelete")
            return True
        except Exception as e:
            logger_error(f"Failed to delete solved suggestion: {e}", "ai_autodelete")
            return False

    def check_file_size_and_cleanup(self):
        """
        Rule 5: File Size Check - agar galti se bhi file 50KB se badi ho jaye,
        to Jarvis apne aap purani suggestions ko delete karke file ko khaali kar de.
        """
        try:
            suggestions = file_manager.load_ai_suggestions()

            # Calculate file size estimate
            # Each suggestion approx 1KB, so if > 50KB = >50 suggestions
            # But we limit to 5 max anyway, so this is a safety check
            file_size = os.path.getsize(self.suggestions_file) if os.path.exists(self.suggestions_file) else 0

            if file_size > 50 * 1024:  # 50KB
                logger_info(f"AI suggestions file large ({file_size//1024}KB), cleaning up", "ai_autodelete")
                # Delete all suggestions and clear file
                file_manager.save_ai_suggestions([])
                # Add 1-line summary
                summary = "File size check: purani suggestions delete kar di gayi"
                file_manager.add_to_memory(summary, type="ai_maintenance")

            return True
        except Exception as e:
            logger_error(f"Failed to check file size: {e}", "ai_autodelete")
            return False

    def enforce_all_rules(self):
        """Enforce all Part 8 rules in sequence"""
        try:
            # Rule 1: One suggestion at a time
            self.enforce_one_suggestion_rule()

            # Rule 5: File size check
            self.check_file_size_and_cleanup()

            logger_info("All AI Helpline auto-delete rules enforced", "ai_autodelete")
            return True
        except Exception as e:
            logger_error(f"Failed to enforce auto-delete rules: {e}", "ai_autodelete")
            return False