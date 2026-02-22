"""
Pinecone service using the new LangChain Pinecone API.
"""
from typing import List
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from app.config import Config
from app.services.embedding_service import EmbeddingService
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class PineconeService:
    """Service for managing Pinecone vector store operations."""
    
    def __init__(self):
        self.pc = Pinecone(api_key=Config.PINECONE_API_KEY)
        self.index_name = Config.PINECONE_INDEX_NAME
        self.embeddings = EmbeddingService.get_embeddings()
        self._ensure_index_exists()
    
    def _ensure_index_exists(self):
        """Create Pinecone index if it doesn't exist."""
        try:
            existing_indexes = [index.name for index in self.pc.list_indexes()]
            
            if self.index_name not in existing_indexes:
                logger.info(f"Creating Pinecone index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=Config.PINECONE_DIMENSION,
                    metric='cosine',
                    spec=ServerlessSpec(
                        cloud='aws',
                        region=Config.PINECONE_ENV
                    )
                )
                logger.info(f"Index {self.index_name} created successfully")
            else:
                logger.info(f"Index {self.index_name} already exists")
                
        except Exception as e:
            logger.error(f"Error ensuring index exists: {str(e)}")
            raise
    
    def upsert_documents(self, documents: List, namespace: str):
        """
        Upsert documents to Pinecone with a specific namespace.
        
        Args:
            documents: List of document chunks
            namespace: Namespace for isolation (session_id)
        """
        try:
            logger.info(f"Upserting {len(documents)} documents to namespace: {namespace}")
            
            vector_store = PineconeVectorStore.from_documents(
                documents=documents,
                embedding=self.embeddings,
                index_name=self.index_name,
                namespace=namespace
            )
            
            logger.info(f"Successfully upserted documents to namespace: {namespace}")
            return vector_store
            
        except Exception as e:
            logger.error(f"Error upserting documents: {str(e)}")
            raise
    
    def get_retriever(self, namespace: str):
        """
        Get a retriever for a specific namespace.
        
        Args:
            namespace: Namespace to retrieve from (session_id)
        
        Returns:
            Retriever instance
        """
        try:
            logger.info(f"Creating retriever for namespace: {namespace}")
            
            vector_store = PineconeVectorStore(
                index_name=self.index_name,
                embedding=self.embeddings,
                namespace=namespace
            )
            
            retriever = vector_store.as_retriever(
                search_kwargs={'k': Config.PINECONE_TOP_K}
            )
            
            return retriever
            
        except Exception as e:
            logger.error(f"Error creating retriever: {str(e)}")
            raise
