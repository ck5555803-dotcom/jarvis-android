#!/usr/bin/env python3
"""
Jarvis Run Script
Double-click this file to start Jarvis from backup
"""

import os
import sys

# Add jarvis_python directory to path
jarvis_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jarvis_python")
sys.path.insert(0, jarvis_dir)
sys.path.insert(0, os.path.dirname(jarvis_dir))

from jarvis_python.main import main

if __name__ == "__main__":
    sys.exit(main())
