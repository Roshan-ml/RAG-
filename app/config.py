"""
Configuration module for RAG Production Application.
Validates and loads environment variables with fail-fast behavior.
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration with validation."""
    
    # Required environment variables
    REQUIRED_VARS = [
        'GROQ_API_KEY',
        'PINECONE_API_KEY',
        'PINECONE_ENV',
        'PINECONE_INDEX_NAME'
    ]
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'supersecret')
    FLASK_ENV = os.getenv('FLASK_ENV', 'production')
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024  # 20MB max file size
    
    # Groq Configuration
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    GROQ_MODEL = 'llama-3.1-8b-instant'
    GROQ_TEMPERATURE = 0.6
    
    # Pinecone Configuration
    PINECONE_API_KEY = os.getenv('PINECONE_API_KEY')
    PINECONE_ENV = os.getenv('PINECONE_ENV')
    PINECONE_INDEX_NAME = os.getenv('PINECONE_INDEX_NAME', 'rag-production')
    PINECONE_DIMENSION = 384
    PINECONE_TOP_K = 4
    
    # Embedding Configuration
    EMBEDDING_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
    
    # Text Splitting Configuration
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    @classmethod
    def validate(cls):
        """Validate that all required environment variables are set."""
        missing_vars = []
        for var in cls.REQUIRED_VARS:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_vars)}\n"
                f"Please set these variables in your .env file or environment."
            )
        
        return True


# Validate configuration on import
Config.validate()
