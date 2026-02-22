"""
Embedding service using HuggingFace sentence-transformers.
"""
from app.extensions import Extensions
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class EmbeddingService:
    """Service for generating embeddings."""
    
    @staticmethod
    def get_embeddings():
        """
        Get the embedding model instance (singleton).
        
        Returns:
            HuggingFaceEmbeddings instance
        """
        logger.info("Retrieving embedding model")
        return Extensions.get_embeddings()
