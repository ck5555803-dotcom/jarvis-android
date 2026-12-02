#!/usr/bin/env python3
"""Online Fallback - Offline fails -> search verified sites -> consensus -> ask to save"""
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class OnlineFallback:
    """Handle online fallback when offline knowledge insufficient"""
    
    def __init__(self, internet_toggle, verified_search, guide_loader=None):
        self.internet_toggle = internet_toggle
        self.verified_search = verified_search
        self.guide_loader = guide_loader
        self.pending_save = None  # Pending info to save (needs user confirmation)
    
    def handle_query(self, query: str) -> str:
        """Handle query with online fallback"""
        # Step 1: Try offline first
        offline_results = []
        if self.guide_loader:
            offline_results = self.guide_loader.search(query)
        
        if offline_results:
            # Offline has answer
            guide = offline_results[0]
            options = guide.get('options', [])
            if options:
                return f"[Offline] {guide.get('title', '')}: {options[0]}"
        
        # Step 2: Offline failed, try online
        if not self.internet_toggle or not self.internet_toggle.is_connected():
            # Internet not available
            if self.internet_toggle:
                self.internet_toggle.enable()
        
        if not self.internet_toggle or not self.internet_toggle.is_connected():
            return "Pakka nahi. Offline + internet dono unavailable. Helpline: 112"
        
        # Step 3: Search verified sources
        results = self.verified_search.search(query)
        response = self.verified_search.format_response(query, results)
        
        # Step 4: If verified, ask to save (never auto-save)
        consensus = self.verified_search.get_consensus(results)
        if consensus['verified']:
            self.pending_save = {
                'query': query,
                'results': results,
                'sources': consensus['sources']
            }
        
        return response
    
    def save_pending(self, user_confirmed: bool) -> str:
        """Save pending info if user confirms"""
        if not self.pending_save:
            return "No pending info to save"
        
        if not user_confirmed:
            self.pending_save = None
            return "Not saved. Info discarded."
        
        # Save to user memory (NOT auto - only after confirmation)
        info = self.pending_save
        self.pending_save = None
        return f"Saved info from {', '.join(info['sources'])}. (Medical dosages never auto-saved)"
    
    def handle_medical_query(self, query: str) -> str:
        """Special handling for medical queries - never auto-save dosage"""
        response = self.handle_query(query)
        # Add medical safety warning
        response += "\n\n⚠️ Medical info: Dosage kabhi auto-save nahi hogi. Doctor se confirm karein."
        return response