"""
Diagram Generator Module
8 methods for visualizing data, flows, and diagrams
Part of feature: Diagram Generator (Phase 11)
"""

import json
import os
from typing import Dict, Any, List, Optional
from utils.logger import logger


class DiagramGenerator:
    """Generates various types of diagrams and visualizations."""

    DIAGRAM_TYPES = [
        "flowchart",
        "sequence",
        "class",
        "state",
        "pie",
        "bar",
        "network",
        "mindmap"
    ]

    def generate(self, diagram_type: str, data: Dict[str, Any]) -> Optional[str]:
        """Generate diagram source code based on type and data"""
        try:
            if diagram_type not in self.DIAGRAM_TYPES:
                logger.error(f"Unknown diagram type: {diagram_type}", feature="diagram_generator")
                return None

            if diagram_type == "flowchart":
                return self._generate_flowchart(data)
            elif diagram_type == "sequence":
                return self._generate_sequence(data)
            elif diagram_type == "class":
                return self._generate_class_diagram(data)
            elif diagram_type == "state":
                return self._generate_state_diagram(data)
            elif diagram_type == "pie":
                return self._generate_pie(data)
            elif diagram_type == "bar":
                return self._generate_bar(data)
            elif diagram_type == "network":
                return self._generate_network(data)
            elif diagram_type == "mindmap":
                return self._generate_mindmap(data)

            return None
        except Exception as e:
            logger.error(f"Diagram generation error: {e}", feature="diagram_generator")
            return None

    def _generate_flowchart(self, data: Dict[str, Any]) -> str:
        """Generate Mermaid flowchart"""
        nodes = data.get("nodes", [])
        edges = data.get("edges", [])
        
        lines = ["flowchart TD"]
        for node in nodes:
            lines.append(f'    {node["id"]}["{node["label"]}"]')
        for edge in edges:
            lines.append(f'    {edge["from"]} --> {edge["to"]}')
        return "\n".join(lines)

    def _generate_sequence(self, data: Dict[str, Any]) -> str:
        """Generate Mermaid sequence diagram"""
        participants = data.get("participants", [])
        actions = data.get("actions", [])
        
        lines = ["sequenceDiagram"]
        for p in participants:
            lines.append(f'    participant {p}')
        for action in actions:
            lines.append(f'    {action["from"]} -> {action["to"]}: {action["message"]}')
        return "\n".join(lines)

    def _generate_class_diagram(self, data: Dict[str, Any]) -> str:
        """Generate Mermaid class diagram"""
        classes = data.get("classes", [])
        
        lines = ["classDiagram"]
        for cls in classes:
            lines.append(f'    class {cls["name"]} {{')
            for attr in cls.get("attributes", []):
                lines.append(f'        {attr}')
            for method in cls.get("methods", []):
                lines.append(f'        {method}')
            lines.append('    }')
        for rel in data.get("relationships", []):
            lines.append(f'    {rel["from"]} -->{rel["type"]} {rel["to"]}')
        return "\n".join(lines)

    def _generate_state_diagram(self, data: Dict[str, Any]) -> str:
        """Generate Mermaid state diagram"""
        states = data.get("states", [])
        transitions = data.get("transitions", [])
        
        lines = ["stateDiagram-v2"]
        for state in states:
            lines.append(f'    [*] --> {state["name"]}')
            lines.append(f'    {state["name"]} -->')
        for t in transitions:
            lines.append(f'    {t["from"]} --> {t["to"]}: {t.get("event", "event")}')
        return "\n".join(lines)

    def _generate_pie(self, data: Dict[str, Any]) -> str:
        """Generate Mermaid pie chart"""
        sections = data.get("sections", [])
        labels = [s.get("label", "unknown") for s in sections]
        values = [s.get("value", 0) for s in sections]
        
        lines = ["pie"]
        for label, value in zip(labels, values):
            lines.append(f'    "{label}" : {value}')
        return "\n".join(lines)

    def _generate_bar(self, data: Dict[str, Any]) -> str:
        """Generate Mermaid bar chart"""
        items = data.get("items", [])
        labels = [i.get("label", "unknown") for i in items]
        values = [i.get("value", 0) for i in items]
        
        lines = ["bar chart"]
        for label, value in zip(labels, values):
            lines.append(f'    "{label}" : {value}')
        return "\n".join(lines)

    def _generate_network(self, data: Dict[str, Any]) -> str:
        """Generate network graph"""
        nodes = data.get("nodes", [])
        edges = data.get("edges", [])
        
        lines = ["graph TD"]
        for node in nodes:
            lines.append(f'    {node["id"]} [{node["label"]}]')
        for edge in edges:
            lines.append(f'    {edge["from"]} --> {edge["to"]}')
        return "\n".join(lines)

    def _generate_mindmap(self, data: Dict[str, Any]) -> str:
        """Generate mind map"""
        center = data.get("center", "Central Topic")
        branches = data.get("branches", [])
        
        lines = [f'    {center}']
        for branch in branches:
            lines.append(f'    {branch["title"]} --> {branch["detail"]}')
        return "\n".join(lines)

    def get_available_types(self) -> List[str]:
        """Get available diagram types"""
        return self.DIAGRAM_TYPES


# Global diagram generator instance
diagram_generator = DiagramGenerator()