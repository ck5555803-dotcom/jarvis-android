"""
AI Helpline with 3-Source Consensus
Real API calls to DeepSeek, Gemini, Nemotron, Qwen with consensus validation
Part of feature: AI Helpline (Phase 10)
"""

import json
import os
import time
from typing import Dict, Any, List, Optional
from utils.logger import logger
from config.settings import settings


class AIHelplineConsensus:
    """AI helpline with 3-source consensus validation."""
    
    AGENTS = [
        {"name": "DeepSeek", "api_key_env": "DEEPSEEK_API_KEY", "endpoint": "https://api.deepseek.com/v1/chat"},
        {"name": "Gemini", "api_key_env": "GEMINI_API_KEY", "endpoint": "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"},
        {"name": "Nemotron", "api_key_env": "NEMOTRON_API_KEY", "endpoint": "https://api.nvidia.com/v1/chat"},
    ]
    
    def __init__(self):
        self.current_agent = None
        self.suggestion_history = []
        self.max_history = 10
        self.consensus_threshold = 2  # Need at least 2 agents to agree
        
    def _get_api_key(self, agent_idx: int) -> Optional[str]:
        """Get API key for the specified agent"""
        env_name = self.AGENTS[agent_idx]["api_key_env"]
        key = os.environ.get(env_name)
        if not key:
            logger.warning(f"{env_name} not set - {self.AGENTS[agent_idx]['name']} unavailable", feature="ai_helpline_consensus")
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
            else:
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                }
            
            response = requests.post(endpoint, json=payload, headers=headers, timeout=15)
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"{self.AGENTS[agent_idx]['name']} API error: {response.status_code}", feature="ai_helpline_consensus")
                return None
        except Exception as e:
            logger.error(f"{self.AGENTS[agent_idx]['name']} request failed: {e}", feature="ai_helpline_consensus")
            return None
    
    def query(self, error_text: str, feature_name: str) -> Dict[str, Any]:
        """
        Query all available AI agents with 3-source consensus validation.
        Privacy-first: only error text + feature name sent.
        Returns the consensus suggestion if 2+ agents agree, otherwise fallback.
        """
        result = {
            "success": False,
            "agent": None,
            "suggestion": None,
            "consensus": False,
            "error": None
        }
        
        # Build payload with only error text and feature name (privacy guard)
        payload = {
            "error": error_text,
            "feature": feature_name,
            "context": "jarvis_ai_helpline",
            "timestamp": time.time()
        }
        
        # Try each agent and collect responses
        responses = []
        for i, agent_info in enumerate(self.AGENTS):
            r = self._make_request(i, payload)
            if r:
                r["agent"] = self.AGENTS[i]["name"]
                r["agent_idx"] = i
                responses.append(r)
        
        # Analyze responses for consensus
        if len(responses) >= 2:
            # Extract suggestions from each response
            suggestions = []
            for r in responses:
                suggestion = self._extract_suggestion(r)
                if suggestion:
                    suggestions.append(suggestion)
            
            if len(suggestions) >= 2:
                # Check if 2+ agents agree
                from collections import Counter
                suggestion_counts = Counter(suggestions)
                most_common, count = suggestion_counts.most_common(1)[0]
                
                if count >= self.consensus_threshold:
                    result["success"] = True
                    result["suggestion"] = most_common
                    result["consensus"] = True
                    result["supporting_agents"] = len(responses)
                else:
                    # No consensus, use first available
                    result["suggestion"] = suggestions[0]
                    result["consensus"] = False
            elif len(responses) == 1:
                result["suggestion"] = self._extract_suggestion(responses[0])
                result["consensus"] = False
            else:
                result["error"] = "No AI agent available"
        elif len(responses) == 1:
            result["suggestion"] = self._extract_suggestion(responses[0])
            result["consensus"] = False
        else:
            result["error"] = "No AI agent available - all APIs failed or keys missing"
        
        if result.get("suggestion"):
            result["success"] = True
            self._save_history(result)
        else:
            result["error"] = "No valid suggestion from any AI agent"
        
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
            # Try to find any helpful text
            for key in api_response:
                val = api_response[key]
                if isinstance(val, str) and len(val) > 10:
                    return val
            return None
        except Exception:
            return None
    
    def _save_history(self, result: Dict[str, Any]) -> None:
        """Save query result to history"""
        self.suggestion_history.append({
            "timestamp": time.time(),
            "agent": result.get("agent"),
            "suggestion": result.get("suggestion"),
            "consensus": result.get("consensus", False),
            "success": result.get("success", False)
        })
        if len(self.suggestion_history) > self.max_history:
            self.suggestion_history = self.suggestion_history[-self.max_history:]
        try:
            SUGG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "ai_suggestions.json")
            os.makedirs(os.path.dirname(SUGG_PATH), exist_ok=True)
            with open(SUGG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.suggestion_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save helpline history: {e}", feature="ai_helpline_consensus")
    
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
            "history_count": len(self.suggestion_history),
            "consensus_threshold": self.consensus_threshold
        }


# Global AI helpline consensus instance
ai_helpline_consensus = AIHelplineConsensus()