"""
AI Helpline Real API Integration
Real API calls to DeepSeek, Gemini, Nemotron, Qwen
Part of feature: AI Helpline (Phase 10)
"""

import json
import os
import time
from typing import Dict, Any, List, Optional
from utils.logger import logger
from config.settings import settings


class AIHelplineReal:
    """Real AI helpline API calls to external providers."""

    AGENTS = [
        {"name": "DeepSeek", "api_key_env": "DEEPSEEK_API_KEY", "endpoint": "https://api.deepseek.com/v1/chat"},
        {"name": "Gemini", "api_key_env": "GEMINI_API_KEY", "endpoint": "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"},
        {"name": "Nemotron", "api_key_env": "NEMOTRON_API_KEY", "endpoint": "https://api.nvidia.com/v1/chat"},
        {"name": "Qwen", "api_key_env": "QWEN_API_KEY", "endpoint": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"},
    ]

    def __init__(self):
        self.current_agent = None
        self.suggestion_history = []
        self.max_history = 10

    def _get_api_key(self, agent_idx: int) -> Optional[str]:
        """Get API key for the specified agent"""
        env_name = self.AGENTS[agent_idx]["api_key_env"]
        key = os.environ.get(env_name)
        if not key:
            logger.warning(f"{env_name} not set - {self.AGENTS[agent_idx]['name']} unavailable", feature="ai_helpline_real")
        return key

    def _make_request(self, agent_idx: int, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Make API request to the specified agent"""
        api_key = self._get_api_key(agent_idx)
        if not api_key:
            return None

        endpoint = self.AGENTS[agent_idx]["endpoint"]
        try:
            import requests

            headers = {}
            if self.AGENTS[agent_idx]["name"] == "Gemini":
                endpoint = f"{endpoint}?key={api_key}"
                headers = {"Content-Type": "application/json"}
            elif self.AGENTS[agent_idx]["name"] in ["DeepSeek", "Nemotron", "Qwen"]:
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                }

            response = requests.post(endpoint, json=payload, headers=headers, timeout=15)
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"{self.AGENTS[agent_idx]['name']} API error: {response.status_code} - {response.text}", feature="ai_helpline_real")
                return None
        except Exception as e:
            logger.error(f"{self.AGENTS[agent_idx]['name']} request failed: {e}", feature="ai_helpline_real")
            return None

    def query(self, error_text: str, feature_name: str) -> Dict[str, Any]:
        """
        Query AI agents for a helpline suggestion with 3-tier fallback.
        Privacy-first: only error text + feature name sent.
        
        Tier 1: Try DeepSeek first
        Tier 2: If DeepSeek fails/invalid, try Gemini
        Tier 3: If Gemini fails/invalid, try Nemotron
        """
        result = {
            "success": False,
            "agent": None,
            "suggestion": None,
            "error": None
        }
        
        # Build payload with only error text and feature name (privacy guard)
        payload = {
            "error": error_text,
            "feature": feature_name,
            "context": "jarvis_ai_helpline",
            "timestamp": time.time()
        }
        
        # Tier 1: Try DeepSeek
        result = self._make_request(0, payload)
        if result and result.get("suggestion"):
            result["agent"] = self.AGENTS[0]["name"]
            result["agent_idx"] = 0
            result["tier"] = 1
        else:
            # Tier 2: Try Gemini
            result = self._make_request(1, payload)
            if result and result.get("suggestion"):
                result["agent"] = self.AGENTS[1]["name"]
                result["agent_idx"] = 1
                result["tier"] = 2
            else:
                # Tier 3: Try Nemotron
                result = self._make_request(2, payload)
                if result and result.get("suggestion"):
                    result["agent"] = self.AGENTS[2]["name"]
                    result["agent_idx"] = 2
                    result["tier"] = 3
                else:
                    result["error"] = "No AI agent available - all APIs failed or keys missing"
        
        if result.get("suggestion") and not result.get("error"):
            result["success"] = True
            # Save to history with tier info
            result["tier"] = result.get("tier", 0)
            self._save_history(result)
        elif not result.get("suggestion") and not result.get("error"):
            # This means we exhausted all tiers without valid suggestion
            result["error"] = "No AI agent available - all APIs failed or keys missing"
        
        return result

    def _extract_suggestion(self, api_response: Dict[str, Any]) -> Optional[str]:
        """Extract helpful suggestion from API response"""
        try:
            # Try common response formats
            if "choices" in api_response:
                message = api_response["choices"][0].get("message", {})
                return message.get("content") or message.get("text")
            if "content" in api_response:
                return api_response["content"]
            if "text" in api_response:
                return api_response["text"]
            if "message" in api_response:
                return api_response["message"]
            return None
        except Exception:
            return None

    def _save_history(self, result: Dict[str, Any]) -> None:
        """Save query result to history"""
        self.suggestion_history.append({
            "timestamp": time.time(),
            "agent": result.get("agent"),
            "suggestion": result.get("suggestion"),
            "success": result.get("success", False)
        })
        # Keep only last 10
        if len(self.suggestion_history) > self.max_history:
            self.suggestion_history = self.suggestion_history[-self.max_history:]
        # Save to file
        try:
            SUGG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "ai_suggestions.json")
            os.makedirs(os.path.dirname(SUGG_PATH), exist_ok=True)
            with open(SUGG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.suggestion_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save helpline history: {e}", feature="ai_helpline_real")

    def get_status(self) -> Dict[str, Any]:
        """Get helpline status"""
        available = []
        for agent_info in self.AGENTS:
            key = os.environ.get(agent_info["api_key_env"])
            available.append({
                "name": agent_info["name"],
                "available": key is not None,
                "env_var": agent_info["api_key_env"]
            })
        return {
            "agents_available": available,
            "history_count": len(self.suggestion_history)
        }


# Global AI helpline instance
ai_helpline = AIHelplineReal()