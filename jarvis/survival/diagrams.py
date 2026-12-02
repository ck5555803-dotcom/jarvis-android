#!/usr/bin/env python3
"""Diagram Explainer - 8 methods to explain concepts"""
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class DiagramExplainer:
    """8 methods to explain concepts via diagrams"""
    
    METHODS = [
        'text_description', 'ascii_art', 'mermaid', 'svg',
        'step_by_step', 'analogy', 'visual_description', 'code'
    ]
    
    def explain(self, concept: str, method: str = 'text_description') -> str:
        """Generate explanation using specified method"""
        generators = {
            'text_description': self._text_description,
            'ascii_art': self._ascii_art,
            'mermaid': self._mermaid,
            'svg': self._svg,
            'step_by_step': self._step_by_step,
            'analogy': self._analogy,
            'visual_description': self._visual_description,
            'code': self._code,
        }
        gen = generators.get(method, self._text_description)
        return gen(concept)
    
    def explain_all(self, concept: str) -> Dict[str, str]:
        """Generate all 8 method explanations"""
        return {m: self.explain(concept, m) for m in self.METHODS}
    
    def _text_description(self, concept: str) -> str:
        return f"[Text] {concept}: A detailed textual explanation of the concept."
    
    def _ascii_art(self, concept: str) -> str:
        return f"[ASCII]\n  +---+\n  | {concept[:10]} |\n  +---+\n  ASCII diagram representation."
    
    def _mermaid(self, concept: str) -> str:
        return f"[Mermaid]\n```mermaid\ngraph TD\n  A[{concept}] --> B[Step 1]\n  B --> C[Step 2]\n```"
    
    def _svg(self, concept: str) -> str:
        return f"[SVG]\n<svg><text>{concept}</text></svg>"
    
    def _step_by_step(self, concept: str) -> str:
        return f"[Steps] 1. Understand {concept}\n2. Break into parts\n3. Apply practically"
    
    def _analogy(self, concept: str) -> str:
        return f"[Analogy] Think of {concept} like a familiar everyday object."
    
    def _visual_description(self, concept: str) -> str:
        return f"[Visual] Imagine {concept} as a diagram with labeled parts."
    
    def _code(self, concept: str) -> str:
        return f"[Code]\n# {concept}\nprint('Explaining: {concept}')"