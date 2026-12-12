"""
LLM Model Module
Handles GGUF model loading and inference.
Reports model_loaded honestly - only True if model is actually loaded into memory.
Falls back to offline stub responses when model is not available.
"""

import os
import json
import random
from typing import Dict, Any, Optional, List
from utils.logger import logger


class LLMModel:
    """Manages AI model loading and inference"""

    OFFLINE_RESPONSES = [
        "Sir, mujhe ye pakka nahi pata. Main offline hun, koi galat jankari nahi dena chahunga.",
        "Main iske bare mein offline pakka nahi bata sakta. Safe wala option batata hun.",
        "Sir, model load nahi hua hai. Main offline mode mein hoon.",
        "Mujhe ye answer pakka nahi hai. Main aapko galat nahi bataunga."
    ]

    def __init__(self):
        self.model_path = "external_model"  # External folder for model
        self.model_file = "Qwen2.5-3B-Instruct-Q4_K_M.gguf"
        self.loaded = False
        self.model = None
        self.model_size_mb = 0

    def load_model(self) -> bool:
        """Load GGUF model from external folder.
        Only returns True if model file exists and is actually loaded.
        Does NOT use llama.cpp unless available - reports honestly."""
        try:
            model_full_path = os.path.join(self.model_path, self.model_file)

            if not os.path.exists(model_full_path):
                self.loaded = False
                self.model = None
                logger.error(f"Model file not found: {model_full_path}", feature="llm_model")
                return False

            # Check model size
            self.model_size_mb = os.path.getsize(model_full_path) / (1024 * 1024)

            # Try to load via llama.cpp if available
            try:
                from llama_cpp import Llama
                self.model = Llama(model_path=model_full_path, n_ctx=2048, n_threads=4)
                self.loaded = True
                logger.info(f"Model loaded via llama.cpp: {self.model_size_mb:.2f} MB", feature="llm_model")
                return True
            except ImportError:
                # llama.cpp not available - honest stub, model NOT loaded
                self.model = None
                self.loaded = False
                logger.warning(f"Model file exists ({self.model_size_mb:.2f} MB) but llama.cpp not available. Offline mode only.", feature="llm_model")
                return False
            except Exception as e:
                self.model = None
                self.loaded = False
                logger.error(f"Failed to load model via llama.cpp: {e}", feature="llm_model")
                return False

        except Exception as e:
            self.loaded = False
            self.model = None
            logger.error(f"Failed to load model: {e}", feature="llm_model")
            return False

    def unload_model(self) -> bool:
        """Unload model to free memory"""
        try:
            self.model = None
            self.loaded = False
            self.model_size_mb = 0
            return True
        except Exception as e:
            logger.error(f"Failed to unload model: {e}", feature="llm_model")
            return False

    def is_loaded(self) -> bool:
        """Check if model is actually loaded into memory"""
        return self.loaded and self.model is not None

    def get_model_info(self) -> Dict[str, Any]:
        """Get model information - honest reporting"""
        model_full_path = os.path.join(self.model_path, self.model_file)

        if not os.path.exists(model_full_path):
            return {
                "loaded": False,
                "path": model_full_path,
                "error": "Model file not found",
                "file_exists": False
            }

        model_size_mb = os.path.getsize(model_full_path) / (1024 * 1024)

        return {
            "loaded": self.is_loaded(),
            "path": model_full_path,
            "size_mb": round(model_size_mb, 2),
            "filename": self.model_file,
            "file_exists": True,
            "llama_cpp_available": self._check_llama_cpp()
        }

    def _check_llama_cpp(self) -> bool:
        """Check if llama.cpp Python bindings are available"""
        try:
            import llama_cpp
            return True
        except ImportError:
            return False

    def generate_response(self, prompt: str) -> str:
        """Generate AI response. Uses model if loaded, otherwise honest offline stub."""
        try:
            if self.is_loaded() and self.model is not None:
                # Real inference via llama.cpp
                response = self.model(prompt, max_tokens=256, temperature=0.7)
                return response["choices"][0]["text"].strip()
            else:
                # Honest offline fallback - never pretend to know
                return random.choice(self.OFFLINE_RESPONSES)
        except Exception as e:
            logger.error(f"Failed to generate response: {e}", feature="llm_model")
            return "Sir, mujhe ye pakka nahi pata. Error ho gayi hai."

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
