"""
PDF loading service using PyPDFLoader and text splitting.
"""
import os
import tempfile
from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.config import Config
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class PDFLoaderService:
    """Service for loading and processing PDF files."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=Config.CHUNK_SIZE,
            chunk_overlap=Config.CHUNK_OVERLAP
        )
    
    def load_and_split_pdf(self, file) -> tuple[List, str]:
        """
        Load a PDF file and split it into chunks.
        
        Args:
            file: Uploaded file object
        
        Returns:
            Tuple of (document_chunks, temp_filepath)
        """
        # Save to temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_filepath = temp_file.name
        
        try:
            file.save(temp_filepath)
            logger.info(f"Saved PDF to temporary file: {temp_filepath}")
            
            # Load PDF
            loader = PyPDFLoader(temp_filepath)
            documents = loader.load()
            logger.info(f"Loaded {len(documents)} pages from PDF")
            
            # Split into chunks
            chunks = self.text_splitter.split_documents(documents)
            logger.info(f"Split into {len(chunks)} chunks")
            
            return chunks, temp_filepath
            
        except Exception as e:
            logger.error(f"Error loading PDF: {str(e)}")
            # Clean up temp file on error
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)
            raise
    
    def process_multiple_pdfs(self, files) -> tuple[List, List[str]]:
        """
        Process multiple PDF files.
        
        Args:
            files: List of uploaded file objects
        
        Returns:
            Tuple of (all_chunks, temp_filepaths)
        """
        all_chunks = []
        temp_filepaths = []
        
        for file in files:
            chunks, temp_path = self.load_and_split_pdf(file)
            all_chunks.extend(chunks)
            temp_filepaths.append(temp_path)
        
        logger.info(f"Processed {len(files)} PDFs into {len(all_chunks)} total chunks")
        return all_chunks, temp_filepaths
