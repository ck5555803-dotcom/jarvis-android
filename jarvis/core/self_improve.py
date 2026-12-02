#!/usr/bin/env python3
"""Self-Improvement Guard - Requires permission for any self-modification"""
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class SelfImproveGuard:
    """Guard for self-modification - requires user permission"""
    
    def __init__(self, codeword_manager=None):
        self.codeword_manager = codeword_manager
        self.pending_changes = []
        
    def request_change(self, change_type: str, description: str, 
                       callback: Optional[Callable] = None) -> bool:
        """Request permission for a self-modification"""
        change = {
            'type': change_type,
            'description': description,
            'callback': callback,
            'status': 'pending'
        }
        self.pending_changes.append(change)
        logger.info(f"Self-improvement requested: {change_type} - {description}")
        return True
    
    def approve_change(self, change_index: int, codeword: str) -> bool:
        """Approve a pending change (requires codeword)"""
        if not self.codeword_manager or not self.codeword_manager.verify(codeword):
            logger.warning("Codeword verification failed for self-improvement")
            return False
        
        if 0 <= change_index < len(self.pending_changes):
            change = self.pending_changes[change_index]
            change['status'] = 'approved'
            if change.get('callback'):
                change['callback']()
            logger.info(f"Self-improvement approved: {change['type']}")
            return True
        return False
    
    def reject_change(self, change_index: int) -> bool:
        """Reject a pending change"""
        if 0 <= change_index < len(self.pending_changes):
            self.pending_changes[change_index]['status'] = 'rejected'
            logger.info(f"Self-improvement rejected: {self.pending_changes[change_index]['type']}")
            return True
        return False
    
    def get_pending_changes(self) -> list:
        return [c for c in self.pending_changes if c['status'] == 'pending']
    
    def can_modify_guide(self, codeword: str) -> bool:
        """Check if guide.json can be modified"""
        if not self.codeword_manager:
            return False
        return self.codeword_manager.verify(codeword)
    
    def can_modify_memory(self) -> bool:
        """Memory can be modified without codeword (user memory)"""
        return True
    
    def can_modify_settings(self) -> bool:
        """Settings can be modified without codeword"""
        return True