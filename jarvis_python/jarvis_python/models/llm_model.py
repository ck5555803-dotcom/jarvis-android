"""
LLM Model Module - Part of AI Engine

Handles GGUF model loading and inference for 3B-4B parameter 4-bit quantized models.
Target: Qwen2.5-3B-Instruct or Llama-3.2-3B-Instruct (~2.2GB at 4-bit).
Critical for 5GB RAM target phone - lightweight and external model loading.

Rules:
- Model stored in external folder, NOT bundled in APK
- 4-bit quantized ~2.2GB
- Only load if model file exists
- Honest reporting - never pretend model loaded if not
- Falls back to offline stub responses
"""

import os
import json
import random
from typing import Dict, Any, Optional, List
from utils.logger import logger_info, logger_error


class LLMModel:
    """Manages AI model loading and inference"""
    
    # Offline responses when model not available - always honest
    OFFLINE_RESPONSES = [
        "Sir, mujhe ye pakka nahi pata. Main offline hun, koi galat jankari nahi dena chahunga.",
        "Main iske bare mein offline pakka nahi bata sakta. Safe wala option batata hun.",
        "Sir, model load nahi hua hai. Main offline mode mein hoon.",
        "Mujhe ye answer pakka nahi hai. Main aapko galat nahi bataunga.",
        "Sir, ab main koi naya jawab dunga. Sunte raho."
    ]
    
    def __init__(self, model_path="external_model", model_file="Qwen2.5-3B-Instruct-Q4_K_M.gguf"):
        self.model_path = os.path.abspath(model_path)
        self.model_file = model_file
        self.loaded = False
        self.model = None
        self.model_size_mb = 0
        self.llama_available = False
    
    def prepare_model_folder(self):
        """Prepare external model folder - sirf folder banata hai, model nahi"""
        try:
            if not os.path.exists(self.model_path):
                os.makedirs(self.model_path)
                logger_info(f"Created model folder: {self.model_path}", "llm_model")
                return True
            return True
        except Exception as e:
            logger_error(f"Failed to prepare model folder: {e}", "llm_model")
            return False
    
    def check_model_file(self):
        """Check if model file exists and report size"""
        model_full_path = os.path.join(self.model_path, self.model_file)
        if os.path.exists(model_full_path):
            self.model_size_mb = os.path.getsize(model_full_path) / (1024 * 1024)
            return True
        self.model_size_mb = 0
        return False
    
    def load_model(self) -> bool:
        """Load GGUF model from external folder.
        
        Only returns True if model file exists AND is actually loaded.
        Does NOT use llama.cpp unless available - reports honestly.
        External folder se load, APK me nahi bundle.
        """
        try:
            model_full_path = os.path.join(self.model_path, self.model_file)
            
            # Check if model file exists
            if not os.path.exists(model_full_path):
                self.loaded = False
                self.model = None
                self.llama_available = False
                logger_error(f"Model file not found: {model_full_path}", "llm_model")
                return False
            
            # Check model size - should be ~2.2GB for 3B-4bit
            self.model_size_mb = os.path.getsize(model_full_path) / (1024 * 1024)
            
            # Try to load via llama.cpp if available
            try:
                import llama_cpp
                self.llama_available = True
                # Lightweight loading for 5GB RAM target
                self.model = llama_cpp.Llama(
                    model_path=model_full_path,
                    n_ctx=2048,       # Context window
                    n_threads=2,      # Limited threads for 4GB/5GB RAM
                    n_gpu_layers=0,   # No GPU, use CPU
                    verbose=False     # Reduce logging
                )
                self.loaded = True
                logger_info(f"Model loaded via llama.cpp: {self.model_size_mb:.2f} MB", "llm_model")
                return True
            except ImportError:
                # llama.cpp not available - honest stub
                self.model = None
                self.loaded = False
                self.llama_available = False
                logger.warning(f"Model file exists ({self.model_size_mb:.2f} MB) but llama.cpp not available. Offline mode only.", "llm_model")
                return False
            except Exception as e:
                # Failed to load even though file exists
                self.model = None
                self.loaded = False
                self.llama_available = False
                logger.error(f"Failed to load model via llama.cpp: {e}", "llm_model")
                return False
                
        except Exception as e:
            self.loaded = False
            self.model = None
            self.llama_available = False
            logger_error(f"Failed to load model: {e}", "llm_model")
            return False
    
    def unload_model(self) -> bool:
        """Unload model to free memory"""
        try:
            self.model = None
            self.loaded = False
            self.model_size_mb = 0
            return True
        except Exception as e:
            logger_error(f"Failed to unload model: {e}", "llm_model")
            return False
    
    def is_loaded(self) -> bool:
        """Check if model is actually loaded into memory - honest report"""
        return self.loaded and self.model is not None
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information - honest reporting"""
        model_full_path = os.path.join(self.model_path, self.model_file)
        
        if not os.path.exists(model_full_path):
            return {
                "loaded": False,
                "path": model_full_path,
                "error": "Model file not found",
                "file_exists": False,
                "size_mb": 0,
                "llama_cpp_available": False
            }
        
        model_size_mb = os.path.getsize(model_full_path) / (1024 * 1024)
        
        return {
            "loaded": self.is_loaded(),
            "path": model_full_path,
            "size_mb": round(model_size_mb, 2),
            "filename": self.model_file,
            "file_exists": True,
            "llama_cpp_available": self.llama_available,
            "size_warning": "~2.2GB for 3B-4bit model - ensure 5GB RAM phone has space"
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
                # Real inference via llama.cpp - limited for 5GB RAM
                try:
                    response = self.model(
                        prompt, 
                        max_tokens=256, 
                        temperature=0.7,
                        stop=["Sir,", "Sir"],  # Prevent infinite generation
                        echo=False
                    )
                    return response["choices"][0]["text"].strip()
                except Exception:
                    # If inference fails, fall back to offline
                    pass
            
            # Honest offline fallback - never pretend to know
            return random.choice(self.OFFLINE_RESPONSES)
            
        except Exception as e:
            logger_error(f"Failed to generate response: {e}", "llm_model")
            return "Sir, mujhe ye pakka nahi pata. Error ho gayi hai."
    
    def get_offline_response(self):
        """Get a random offline response - for when model is not available"""
        return random.choice(self.OFFLINE_RESPONSES)


# Global LLM model instance
llm_model = LLMModel()