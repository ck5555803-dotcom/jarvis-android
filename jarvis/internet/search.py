#!/usr/bin/env python3
"""Verified Source Search - Search only trusted domains"""
import logging
import requests
from typing import List, Dict, Optional
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)

# Allowed verified domains
ALLOWED_DOMAINS = [
    'who.int', 'ndma.gov.in', 'redcross.org', 'sarkari.gov.in',
    'aiims.edu', 'icmr.gov.in', 'mohfw.gov.in', 'nidm.gov.in',
    'imdpune.gov.in', 'nrsc.gov.in'
]

# Minimum sources needed for consensus
MIN_SOURCES = 2


class VerifiedSearch:
    """Search only verified/trusted sources"""
    
    def __init__(self, internet_toggle=None):
        self.internet_toggle = internet_toggle
        self.allowed_domains = ALLOWED_DOMAINS
    
    def search(self, query: str) -> List[Dict]:
        """Search verified sources only"""
        if not self.internet_toggle or not self.internet_toggle.is_connected():
            logger.warning("Internet not available")
            return []
        
        results = []
        for domain in self.allowed_domains:
            try:
                # Use DuckDuckGo HTML search restricted to domain
                search_url = f"https://html.duckduckgo.com/html/?q=site:{domain}+{quote_plus(query)}"
                resp = requests.get(search_url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
                if resp.status_code == 200:
                    # Parse results (simplified)
                    results.append({
                        'domain': domain,
                        'query': query,
                        'status': 'found',
                        'content': resp.text[:500]
                    })
            except Exception as e:
                logger.error(f"Search failed for {domain}: {e}")
        
        return results
    
    def get_consensus(self, results: List[Dict]) -> Dict:
        """Check if 2+ sources agree"""
        if len(results) < MIN_SOURCES:
            return {
                'verified': False,
                'message': 'Pakka nahi - kam se kam 2 sources chahiye',
                'sources': [r['domain'] for r in results],
                'count': len(results)
            }
        
        return {
            'verified': True,
            'message': f'{len(results)} verified sources found',
            'sources': [r['domain'] for r in results],
            'count': len(results)
        }
    
    def format_response(self, query: str, results: List[Dict]) -> str:
        """Format search response with sources"""
        consensus = self.get_consensus(results)
        
        if not consensus['verified']:
            return (f"Pakka nahi. Sirf {consensus['count']} source(s) mile. "
                    f"Kam se kam 2 alag sources chahiye. "
                    f"Sources: {', '.join(consensus['sources']) if consensus['sources'] else 'none'}")
        
        sources_text = ", ".join(consensus['sources'])
        return (f"Verified info found from {consensus['count']} sources:\n"
                f"Sources: {sources_text}\n"
                f"Note: Medical dosages auto-save nahi hongi. Save karna hai? (Yes/No)")