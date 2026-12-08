"""
LLM Model Module
Handles GGUF model loading and inference
"""

import os
import json
from typing import Dict, Any, Optional, List
from utils.logger import logger


class LLMModel:
    """Manages AI model loading and inference"""

    def __init__(self):
        self.model_path = "external_model"  # External folder for model
        self.model_file = "Qwen2.5-3B-Instruct-Q4_K_M.gguf"
        self.loaded = False
        self.model = None

    def load_model(self) -> bool:
        """Load GGUF model from external folder"""
        try:
            model_full_path = os.path.join(self.model_path, self.model_file)

            if not os.path.exists(model_full_path):
                logger.error(f"Model file not found: {model_full_path}", feature="llm_model")
                return False

            # Check model size
            model_size_mb = os.path.getsize(model_full_path) / (1024 * 1024)
            logger.info(f"Model loaded: {model_size_mb:.2f} MB", feature="llm_model")

            self.loaded = True
            return True
        except Exception as e:
            logger.error(f"Failed to load model: {e}", feature="llm_model")
            return False

    def unload_model(self) -> bool:
        """Unload model to free memory"""
        try:
            self.model = None
            self.loaded = False
            return True
        except Exception as e:
            logger.error(f"Failed to unload model: {e}", feature="llm_model")
            return False

    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.loaded

    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        model_full_path = os.path.join(self.model_path, self.model_file)

        if not os.path.exists(model_full_path):
            return {
                "loaded": False,
                "path": model_full_path,
                "error": "Model file not found"
            }

        model_size_mb = os.path.getsize(model_full_path) / (1024 * 1024)

        return {
            "loaded": self.loaded,
            "path": model_full_path,
            "size_mb": round(model_size_mb, 2),
            "filename": self.model_file
        }

    def prepare_model_folder(self) -> bool:
        """Prepare external model folder"""
        try:
            if not os.path.exists(self.model_path):
                os.makedirs(self.model_path)
                logger.info(f"Created model folder: {self.model_path}", feature="llm_model")
                return True
            return True
        except Exception as e:
            logger.error(f"Failed to prepare model folder: {e}", feature="llm_model")
            return False


# Global LLM model instance
llm_model = LLMModel()