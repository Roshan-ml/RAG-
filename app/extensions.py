"""
Extensions module for singleton instances.
Ensures embeddings and other resources are loaded only once.
"""
from langchain_huggingface import HuggingFaceEmbeddings
from app.config import Config


class Extensions:
    """Singleton container for shared resources."""
    
    _embeddings = None
    
    @classmethod
    def get_embeddings(cls):
        """Get or create the embedding model (singleton pattern)."""
        if cls._embeddings is None:
            cls._embeddings = HuggingFaceEmbeddings(
                model_name=Config.EMBEDDING_MODEL,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
        return cls._embeddings
