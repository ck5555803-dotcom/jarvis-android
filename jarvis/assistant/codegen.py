#!/usr/bin/env python3
"""Code Generation - Generate Python/Kivy code snippets"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class CodeGenerator:
    """Generate code snippets for Android apps"""
    
    TEMPLATES = {
        'kivy_button': '''from kivy.uix.button import Button
btn = Button(text='{text}', size_hint=(None, None), size=(200, 50))
btn.bind(on_press=lambda x: print("Clicked!"))''',
        'kivy_label': '''from kivy.uix.label import Label
label = Label(text='{text}', font_size=20, halign='center')''',
        'kivy_boxlayout': '''from kivy.uix.boxlayout import BoxLayout
layout = BoxLayout(orientation='{orientation}', spacing=10, padding=10)''',
        'kivy_screen': '''from kivy.uix.screenmanager import Screen
class {name}Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Add widgets here
''',
        'android_toast': '''from kivymd.toast import toast
toast("{message}")''',
        'android_intent': '''from jnius import autoclass
Intent = autoclass('android.content.Intent')
Uri = autoclass('android.net.Uri')
intent = Intent(Intent.ACTION_VIEW, Uri.parse("{url}"))''',
    }
    
    def generate(self, template_name: str, **kwargs) -> str:
        """Generate code from template"""
        template = self.TEMPLATES.get(template_name, "")
        if not template:
            return f"# Template '{template_name}' not found"
        try:
            return template.format(**kwargs)
        except KeyError as e:
            return f"# Missing parameter: {e}"
    
    def generate_from_description(self, description: str) -> str:
        """Generate code from natural language description"""
        desc_lower = description.lower()
        
        if 'button' in desc_lower:
            text = 'Click Me'
            if 'text' in desc_lower:
                # Extract text between quotes
                import re
                match = re.search(r'"([^"]*)"', description)
                if match:
                    text = match.group(1)
            return self.generate('kivy_button', text=text)
        
        elif 'label' in desc_lower:
            return self.generate('kivy_label', text='Hello World')
        
        elif 'screen' in desc_lower:
            name = 'My'
            import re
            match = re.search(r'(\w+)\s*screen', desc_lower)
            if match:
                name = match.group(1).capitalize()
            return self.generate('kivy_screen', name=name)
        
        elif 'toast' in desc_lower:
            return self.generate('android_toast', message='Hello!')
        
        elif 'intent' in desc_lower or 'url' in desc_lower or 'browser' in desc_lower:
            return self.generate('android_intent', url='https://example.com')
        
        else:
            return f"# Code generation for: {description}\n# Template not found - provide more specific request"
    
    def list_templates(self) -> list:
        return list(self.TEMPLATES.keys())