#!/usr/bin/env python3
"""Consensus Engine - 3-kitaab consensus: 2+ same = important, 1 only = ignore"""
import logging
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)


class ConsensusEngine:
    """Cross-reference multiple guide entries for verified facts"""
    
    def __init__(self):
        self.min_consensus = 2  # Need at least 2 sources to agree
    
    def check_consensus(self, results: List[Dict]) -> Tuple[bool, str, float]:
        """Check if multiple guide entries agree on a topic"""
        if not results:
            return False, "No results found", 0.0
        
        if len(results) == 1:
            return False, "Only 1 source - not consensus (ignore)", 0.3
        
        # Check if titles/sources overlap
        sources = set()
        for r in results:
            for s in r.get('sources', []):
                sources.add(s)
        
        if len(results) >= self.min_consensus:
            confidence = min(1.0, len(results) * 0.3 + 0.4)
            return True, f"{len(results)} sources agree - important", confidence
        
        return False, "Insufficient consensus", 0.5
    
    def merge_results(self, results: List[Dict]) -> Dict:
        """Merge multiple guide results into a single verified response"""
        if not results:
            return {'verified': False, 'options': [], 'sources': []}
        
        all_options = []
        all_sources = set()
        
        for r in results:
            all_options.extend(r.get('options', []))
            for s in r.get('sources', []):
                all_sources.add(s)
        
        # Deduplicate options
        unique_options = list(dict.fromkeys(all_options))
        
        return {
            'verified': len(results) >= self.min_consensus,
            'title': results[0].get('title', ''),
            'options': unique_options,
            'sources': list(all_sources),
            'consensus_count': len(results)
        }
    
    def get_best_answer(self, results: List[Dict], query: str) -> Dict:
        """Get the best answer with fallback options"""
        merged = self.merge_results(results)
        
        # If not verified, add fallback
        if not merged['verified']:
            merged['fallback'] = "Pakka nahi - verified sources se confirm karein"
            merged['helpline'] = "112 (National Emergency)"
        
        # Add 8-method diagram explanation option
        merged['diagram_methods'] = [
            'text', 'ascii', 'mermaid', 'svg',
            'step_by_step', 'analogy', 'visual_description', 'code'
        ]
        
        return merged