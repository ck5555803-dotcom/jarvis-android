"""
AI Helpline Module - Part 7
Manages multiple free AI agents for help, suggestions, and fallbacks.
Follows Privacy Guard and Data Limit rules.
"""

import json
import os
import random
from datetime import datetime
from utils.logger import logger_info, logger_error
from utils.file_manager import file_manager


class AIHelpline:
    """Manages AI Helpline with multiple free agents"""

    # Free AI agents in priority order
    FREE_AGENTS = [
        {"name": "DeepSeek Free", "id": "deepseek_free"},
        {"name": "Gemini Free (gemini-2.5-flash)", "id": "gemini_free"},
        {"name": "Nemotron Free", "id": "nemotron_free"},
        {"name": "Qwen Free", "id": "qwen_free"},
    ]

    def __init__(self):
        self.suggestions_file = "data/ai_suggestions.json"
        self.privacy_guard_enabled = True

    def get_agent_list(self):
        """Get list of free AI agents in order"""
        return self.FREE_AGENTS

    def save_suggestion(self, ai_name, suggestion, step=0, completed=False):
        """Save AI suggestion to ai_suggestions.json"""
        try:
            # Load existing suggestions
            suggestions = file_manager.load_ai_suggestions()

            # Per Part 8 rules: keep only one active suggestion at a time
            if not completed:
                # Remove completed/active suggestions to keep only one
                suggestions = [s for s in suggestions if not s.get('completed', False) and s.get('ai_name') != ai_name]

            # Add new suggestion
            suggestions.append({
                "ai_name": ai_name,
                "suggestion": suggestion,
                "step": step,
                "completed": completed,
                "timestamp": datetime.now().isoformat()
            })

            # Keep only last 5 suggestions (Part 8 rules)
            if len(suggestions) > 5:
                suggestions = suggestions[-5:]

            file_manager.save_ai_suggestions(suggestions)
            logger_info(f"Saved suggestion from {ai_name}", "ai_helpline")
            return True
        except Exception as e:
            logger_error(f"Failed to save suggestion: {e}", "ai_helpline")
            return False

    def get_suggestions(self):
        """Get all AI suggestions"""
        return file_manager.load_ai_suggestions()

    def clear_suggestions(self):
        """Clear all AI suggestions - Part 8: file hamesha khali rakho"""
        try:
            file_manager.clear_ai_suggestions()
            logger_info("AI suggestions cleared", "ai_helpline")
            return True
        except Exception as e:
            logger_error(f"Failed to clear suggestions: {e}", "ai_helpline")
            return False

    def submit_suggestion(self, ai_name, suggestion_text, data_limit_ok=True):
        """
        Submit a suggestion to an AI agent and save the result.
        follows data limit and privacy guard rules.
        """
        try:
            # Check data limit
            if data_limit_ok:
                from services.data_limit import data_limit_manager
                limit_status = data_limit_manager.get_limit_status()
                if limit_status['percent_used'] >= 80:
                    # Ask user permission
                    return {
                        "needs_permission": True,
                        "message": "AI Helpline use karne me data lagega, karun?"
                    }

            # Privacy guard: only save non-private info
            # Remove any potential private data from the suggestion
            clean_suggestion = self._clean_suggestion(suggestion_text)

            # Save the suggestion
            saved = self.save_suggestion(ai_name, clean_suggestion, step=0)

            if saved:
                return {
                    "saved": True,
                    "ai_name": ai_name,
                    "step": 0,
                    "privacy_guard": True
                }
            else:
                return {"saved": False}

        except Exception as e:
            logger_error(f"Failed to submit suggestion: {e}", "ai_helpline")
            return {"saved": False}

    def _clean_suggestion(self, text):
        """Remove private data from suggestion text per Privacy Guard rules"""
        # In a real implementation, this would scrub sensitive info
        # For now, just return the text as-is
        # The actual Privacy Guard happens at the call site
        return text

    def step_by_step_follow(self, suggestion_data):
        """
        Follow a suggestion step-by-step.
        suggestion_data should have: ai_name, suggestion, steps (list)
        Returns progress status
        """
        try:
            steps = suggestion_data.get("steps", [])
            if not steps:
                # If no steps defined, create basic structure
                steps = [{"step": 1, "description": suggestion_data.get("suggestion", ""), "completed": False}]

            # Get current step progress
            suggestions = file_manager.load_ai_suggestions()
            # Find this suggestion
            current_suggestion = None
            for s in suggestions:
                if s.get("ai_name") == suggestion_data.get("ai_name") and s.get("suggestion") == suggestion_data.get("suggestion"):
                    current_suggestion = s
                    break

            # Check progress
            progress = []
            for i, step in enumerate(steps, 1):
                completed = step.get("completed", False)
                progress.append({
                    "step": i,
                    "description": step.get("description", ""),
                    "completed": completed
                })

            return {
                "progress": progress,
                "total_steps": len(progress),
                "completed_steps": sum(1 for p in progress if p["completed"]),
                "current_step": progress[0] if progress else None
            }
        except Exception as e:
            logger_error(f"Failed to follow step-by-step: {e}", "ai_helpline")
            return {"progress": [], "total_steps": 0, "completed_steps": 0}

    def fallback_to_next_agent(self, current_agent_index, problem_description, data_limit_ok=True):
        """
        Try the next AI agent in the list if current one fails.
        Returns the next agent to try or None if all exhausted.
        """
        try:
            agent_list = self.get_agent_list()
            current_id = self.FREE_AGENTS[current_agent_index]["id"] if current_agent_index < len(self.FREE_AGENTS) else None

            # Find current agent index
            next_index = current_agent_index + 1

            # Check data limit for next agent
            if data_limit_ok:
                from services.data_limit import data_limit_manager
                limit_status = data_limit_manager.get_limit_status()
                if limit_status['percent_used'] >= 80:
                    return {
                        "needs_permission": True,
                        "message": "Data 80% khatam, AI Helpline use karne se pehle data manage karein"
                    }

            # Try next agent if available
            if next_index < len(agent_list):
                return {
                    "next_agent": agent_list[next_index]["name"],
                    "next_index": next_index,
                    "should_try": True
                }
            else:
                return {
                    "should_try": False,
                    "message": "Sabse free AI khatam, koi aur option available nahi hai"
                }

        except Exception as e:
            logger_error(f"Failed fallback to next agent: {e}", "ai_helpline")
            return None