from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenAI API Configuration from environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

# Model configuration from environment
LLM_FAST_MODEL = os.getenv("LLM_FAST_MODEL", "gpt-4o-mini")  # Fast, cost-effective GPT model
LLM_ADVANCED_MODEL = os.getenv("LLM_ADVANCED_MODEL", "gpt-4o")  # Advanced reasoning GPT model
LLM_VISION_MODEL = os.getenv("LLM_VISION_MODEL", "gpt-4o")  # GPT-4 Vision for video analysis
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-large")  # OpenAI embeddings
EMBEDDING_DIMENSIONS = int(os.getenv("EMBEDDING_DIMENSIONS", "3072"))  # Default for text-embedding-3-large
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))

class LLMClient:
    """Centralized LLM client for all agent operations using OpenAI GPT models"""

    def __init__(self):
        self.api_key = OPENAI_API_KEY
        self.base_url = OPENAI_BASE_URL

        if not self.api_key:
            raise ValueError(
                "OPENAI_API_KEY not found in environment variables. "
                "Please set it in your .env file or environment."
            )

    def get_flash_llm(self, temperature: float = None) -> ChatOpenAI:
        """Get GPT-4o-mini model (fast, cost-effective)"""
        temp = temperature if temperature is not None else LLM_TEMPERATURE
        return ChatOpenAI(
            model=LLM_FAST_MODEL,
            api_key=self.api_key,
            base_url=self.base_url,
            temperature=temp
        )

    def get_pro_llm(self, temperature: float = None) -> ChatOpenAI:
        """Get GPT-4o model (advanced reasoning)"""
        temp = temperature if temperature is not None else LLM_TEMPERATURE
        return ChatOpenAI(
            model=LLM_ADVANCED_MODEL,
            api_key=self.api_key,
            base_url=self.base_url,
            temperature=temp
        )

    def get_vision_llm(self, temperature: float = None) -> ChatOpenAI:
        """Get GPT-4 Vision model for video/image analysis"""
        temp = temperature if temperature is not None else LLM_TEMPERATURE
        return ChatOpenAI(
            model=LLM_VISION_MODEL,
            api_key=self.api_key,
            base_url=self.base_url,
            temperature=temp
        )

    def get_embeddings(self) -> OpenAIEmbeddings:
        """Get OpenAI embedding model (text-embedding-3-large)"""
        return OpenAIEmbeddings(
            api_key=self.api_key,
            base_url=self.base_url,
            model=EMBEDDING_MODEL,
            dimensions=EMBEDDING_DIMENSIONS
        )

# Global instance
llm_client = LLMClient()