#!/usr/bin/env python3
"""Prompt Builder & Guard System - Hindi/English/Hinglish detection, confidence guard, 3-kitaab consensus"""
import json
import logging
import re
from typing import List, Dict, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

# Language detection patterns
HINDI_PATTERN = re.compile(r'[\u0900-\u097F]')
ENGLISH_PATTERN = re.compile(r'[a-zA-Z]')


class LanguageDetector:
    """Detect input language: Hindi, English, or Hinglish"""
    
    @staticmethod
    def detect(text: str) -> str:
        has_hindi = bool(HINDI_PATTERN.search(text))
        has_english = bool(ENGLISH_PATTERN.search(text))
        
        if has_hindi and has_english:
            return 'hinglish'
        elif has_hindi:
            return 'hindi'
        elif has_english:
            return 'english'
        return 'hindi'  # Default to Hindi
    
    @staticmethod
    def should_respond_hindi(lang: str) -> bool:
        """Per spec: Hindi command -> Hindi, English -> English, Hinglish -> Hindi"""
        return lang in ('hindi', 'hinglish')


class ConfidenceGuard:
    """Guard against hallucination - 'Pakka nahi' + helpline for low confidence"""
    
    HELPLINES = {
        'medical': "112 (Emergency), 1800-116-117 (AIIMS Poison Centre)",
        'disaster': "112 (NDRF), 1078 (Disaster Helpline)",
        'police': "112, 100",
        'fire': "112, 101",
        'general': "112 (National Emergency)",
    }
    
    def __init__(self, confidence_threshold: float = 0.6):
        self.threshold = confidence_threshold
    
    def check(self, query: str, context: str, guide_results: List[Dict]) -> Tuple[bool, str]:
        """Check if response should be guarded"""
        # If no guide results found for verified topics, guard
        if not guide_results:
            return True, "verified sources not found"
        
        # Check if all results are from verified sources
        verified = all(r.get('verified', False) for r in guide_results)
        if not verified:
            return True, "sources not fully verified"
        
        # Check consensus (Feature 41: 2+ same = important, 1 only = ignore)
        if len(guide_results) == 1:
            return True, "only 1 source - not consensus"
        
        return False, ""
    
    def get_guard_response(self, topic: str, lang: str) -> str:
        """Generate 'pakka nahi' response with helpline"""
        helpline = self.HELPLINES.get(topic, self.HELPLINES['general'])
        if lang == 'english':
            return (f"I'm not sure about this (pakka nahi). "
                    f"Please consult verified sources. "
                    f"Helpline: {helpline}")
        else:
            return (f"Pakka nahi. Isme mujhe certainty nahi hai. "
                    f"Verified sources se confirm karein. "
                    f"Helpline: {helpline}")


class PromptBuilder:
    """Builds prompts with guides.json context, persona, and guard instructions"""
    
    SYSTEM_TEMPLATE = """You are {ai_name}, an AI assistant. Address the user as {address_term}.
You must follow these rules strictly:
1. Only use verified facts from the provided guide context. Never hallucinate.
2. If you are not sure (pakka nahi), say "Pakka nahi" and provide helpline numbers.
3. For medical queries, NEVER auto-save dosages. Always ask user.
4. Respond in {response_lang}. If user speaks Hinglish, respond in Hindi.
5. Be helpful, humorous, and respectful like a real Jarvis.
6. For survival topics, always cite sources.
7. If multiple guide entries agree (2+), treat as important. If only 1, ignore.
8. Never provide information you are not confident about.

Guide Context:
{guide_context}

User Memory:
{memory_context}

Learned Corrections (avoid past mistakes):
{corrections_context}
"""
    
    def __init__(self, persona: Dict, guides_data: List[Dict]):
        self.persona = persona
        self.guides_data = guides_data
        self.guard = ConfidenceGuard()
    
    def build_system_prompt(self, lang: str, memory: Dict, corrections: List) -> str:
        """Build system prompt with context"""
        response_lang = "Hindi" if LanguageDetector.should_respond_hindi(lang) else "English"
        
        guide_context = self._format_guides_for_prompt(lang)
        memory_context = self._format_memory(memory)
        corrections_context = self._format_corrections(corrections)
        
        return self.SYSTEM_TEMPLATE.format(
            ai_name=self.persona.get('ai_name', 'Jarvis'),
            address_term=self.persona.get('address_term', 'Sir'),
            response_lang=response_lang,
            guide_context=guide_context,
            memory_context=memory_context,
            corrections_context=corrections_context
        )
    
    def build_user_prompt(self, user_input: str, chat_history: List[Dict]) -> str:
        """Build full prompt with chat history"""
        history_text = ""
        for msg in chat_history[-10:]:  # Last 10 turns
            role = "User" if msg.get('is_user') else "Assistant"
            history_text += f"{role}: {msg.get('text', '')}\n"
        
        return f"{history_text}User: {user_input}\nAssistant:"
    
    def _format_guides_for_prompt(self, lang: str) -> str:
        """Format relevant guides as context"""
        if not self.guides_data:
            return "No guides loaded."
        
        # Include all guide titles and first option as context
        lines = []
        for guide in self.guides_data[:20]:  # Limit to 20 guides
            title = guide.get('title', '')
            options = guide.get('options', [])
            if options:
                lines.append(f"[{title}] {options[0][:200]}")
        return "\n".join(lines)
    
    def _format_memory(self, memory: Dict) -> str:
        """Format user memory"""
        if not memory:
            return "No personal memory stored."
        return "\n".join(f"- {k}: {v}" for k, v in memory.items())
    
    def _format_corrections(self, corrections: List) -> str:
        """Format learned corrections"""
        if not corrections:
            return "No corrections learned yet."
        return "\n".join(f"- Avoid: {c.get('mistake', '')} -> Instead: {c.get('correction', '')}" 
                        for c in corrections[-5:])  # Last 5 corrections
    
    def retrieve_guides(self, query: str) -> List[Dict]:
        """Retrieve relevant guides based on keywords"""
        query_lower = query.lower()
        results = []
        
        for guide in self.guides_data:
            keywords = guide.get('keywords', [])
            title = guide.get('title', '').lower()
            # Check if any keyword matches or title is in query
            if any(kw.lower() in query_lower for kw in keywords) or title in query_lower:
                results.append(guide)
        
        return results
    
    def check_guard(self, query: str, guide_results: List[Dict], lang: str) -> Tuple[bool, str]:
        """Check if response needs guard"""
        needs_guard, reason = self.guard.check(query, "", guide_results)
        if needs_guard:
            # Determine topic for helpline
            topic = 'general'
            query_lower = query.lower()
            if any(w in query_lower for w in ['bukhar', 'fever', 'dawai', 'medicine', 'pet', 'ulti']):
                topic = 'medical'
            elif any(w in query_lower for w in ['bhukamp', 'baadh', 'aag', 'toofan', 'bijli']):
                topic = 'disaster'
            return True, self.guard.get_guard_response(topic, lang)
        return False, ""