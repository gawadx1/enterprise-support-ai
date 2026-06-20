"""Application configuration loaded from environment variables."""

import os
from functools import lru_cache
from typing import Dict

from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings with environment variable loading and validation."""

    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
    OLLAMA_API_KEY: str = os.getenv("OLLAMA_API_KEY", "")

    VECTORSTORE_DIR: str = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "vectorstores"
    )
    DATA_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

    KNOWLEDGE_BASES: Dict[str, str] = {
        "laptops": os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "laptops.txt"
        ),
        "phones": os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "phones.txt"
        ),
        "software": os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "software.txt"
        ),
    }

    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    SIMILARITY_SEARCH_K: int = 3

    CORS_ORIGINS: str = os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"
    )
    RATE_LIMIT: int = int(os.getenv("RATE_LIMIT", "30"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    def validate(self) -> None:
        """Validate critical configuration values on startup."""
        if not self.OLLAMA_BASE_URL:
            raise ValueError("OLLAMA_BASE_URL must be set")
        if not self.OLLAMA_MODEL:
            raise ValueError("OLLAMA_MODEL must be set")
        for kb_name, kb_path in self.KNOWLEDGE_BASES.items():
            if not os.path.exists(kb_path):
                raise FileNotFoundError(f"Knowledge base file not found: {kb_path}")

    @property
    def cors_origins_list(self) -> list:
        """Parse comma-separated CORS origins into a list."""
        return [
            origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()
        ]


@lru_cache()
def get_settings() -> Settings:
    """Return cached application settings singleton."""
    return Settings()
