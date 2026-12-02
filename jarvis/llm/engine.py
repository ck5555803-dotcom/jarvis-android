#!/usr/bin/env python3
"""LLM Engine - llama.cpp based local inference for 3B-4B GGUF models"""
import logging
import os
from typing import Optional, Callable, List
from pathlib import Path

logger = logging.getLogger(__name__)


class LlamaCppEngine:
    """Wraps llama-cpp-python for offline GGUF model inference"""
    
    def __init__(self, model_path: Optional[str] = None, n_ctx: int = 4096,
                 n_threads: int = 4, n_batch: int = 512, n_gpu_layers: int = 0):
        self.model_path = model_path
        self.n_ctx = n_ctx
        self.n_threads = n_threads
        self.n_batch = n_batch
        self.n_gpu_layers = n_gpu_layers
        self.llm = None
        self.is_loaded = False
        
    def load(self, model_path: Optional[str] = None) -> bool:
        """Load GGUF model with memory mapping"""
        path = model_path or self.model_path
        if not path or not os.path.exists(path):
            logger.error(f"Model file not found: {path}")
            return False
        
        try:
            from llama_cpp import Llama
            self.llm = Llama(
                model_path=path,
                n_ctx=self.n_ctx,
                n_threads=self.n_threads,
                n_batch=self.n_batch,
                n_gpu_layers=self.n_gpu_layers,
                use_mmap=True,
                use_mlock=False,
                verbose=False
            )
            self.is_loaded = True
            logger.info(f"Model loaded: {path}")
            return True
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.is_loaded = False
            return False
    
    def generate(self, prompt: str, max_tokens: int = 512,
                 temperature: float = 0.7, top_p: float = 0.9,
                 stream: bool = False, callback: Optional[Callable] = None) -> str:
        """Generate response from prompt"""
        if not self.is_loaded or not self.llm:
            return "Model not loaded. Please load a model first."
        
        try:
            if stream:
                response = ""
                for token in self.llm(
                    prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    stream=True,
                    stop=["</s>", "User:", "\n\nUser:"]
                ):
                    chunk = token['choices'][0]['text']
                    response += chunk
                    if callback:
                        callback(chunk)
                return response.strip()
            else:
                output = self.llm(
                    prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    stop=["</s>", "User:", "\n\nUser:"]
                )
                return output['choices'][0]['text'].strip()
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return f"Error generating response: {e}"
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        if not self.llm:
            return len(text.split())
        try:
            return len(self.llm.tokenize(text.encode('utf-8')))
        except Exception:
            return len(text.split())
    
    def unload(self):
        """Unload model from memory"""
        if self.llm:
            del self.llm
            self.llm = None
            self.is_loaded = False
            logger.info("Model unloaded")