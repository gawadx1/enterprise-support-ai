"""FAISS vector store management for knowledge base embeddings."""

import os
from typing import Dict, List, Optional

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger(__name__)


class VectorStoreManager:
    """Manages creation, persistence, and loading of FAISS vector stores."""

    def __init__(self) -> None:
        settings = get_settings()
        self.embeddings = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        )
        self.stores: Dict[str, FAISS] = {}
        self.settings = settings
        self._initialize_stores()

    def _initialize_stores(self) -> None:
        """Load existing vector stores from disk or create new ones."""
        for kb_name, kb_path in self.settings.KNOWLEDGE_BASES.items():
            store_dir = os.path.join(self.settings.VECTORSTORE_DIR, kb_name)
            if os.path.exists(store_dir) and os.listdir(store_dir):
                try:
                    self.stores[kb_name] = FAISS.load_local(
                        store_dir,
                        self.embeddings,
                        allow_dangerous_deserialization=True,
                    )
                    logger.info("Loaded vector store: %s", kb_name)
                except Exception as exc:
                    logger.warning(
                        "Failed to load store '%s', recreating: %s", kb_name, exc
                    )
                    self.stores[kb_name] = self._create_store(
                        kb_name, kb_path, store_dir
                    )
            else:
                logger.info("Creating vector store: %s", kb_name)
                self.stores[kb_name] = self._create_store(kb_name, kb_path, store_dir)

    def _create_store(self, kb_name: str, kb_path: str, store_dir: str) -> FAISS:
        """Create a new FAISS vector store from a knowledge base text file."""
        os.makedirs(store_dir, exist_ok=True)
        with open(kb_path, "r", encoding="utf-8") as f:
            text = f.read()
        docs = self.text_splitter.create_documents([text])
        store = FAISS.from_documents(docs, self.embeddings)
        store.save_local(store_dir)
        logger.info(
            "Created and persisted vector store: %s (%d chunks)", kb_name, len(docs)
        )
        return store

    def get_store(self, kb_name: str) -> Optional[FAISS]:
        """Retrieve a vector store by knowledge base name."""
        return self.stores.get(kb_name)

    def similarity_search(self, kb_name: str, query: str, k: int = 3) -> List:
        """Perform similarity search on a knowledge base.

        Args:
            kb_name: Name of the knowledge base.
            query: Search query string.
            k: Number of results to return.

        Returns:
            List of matching documents.
        """
        store = self.get_store(kb_name)
        if not store:
            logger.warning("Knowledge base '%s' not found", kb_name)
            return []
        results = store.similarity_search(query, k=k)
        logger.debug(
            "Similarity search on '%s' returned %d results", kb_name, len(results)
        )
        return results

    def list_available_kbs(self) -> List[str]:
        """Return names of all loaded knowledge bases."""
        return list(self.stores.keys())
