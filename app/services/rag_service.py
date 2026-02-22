"""
RAG service with streaming support using LangChain 0.3.x Runnable API.
"""
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from app.config import Config
from app.services.pinecone_service import PineconeService
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class RAGService:
    """Service for RAG question answering with streaming."""
    
    def __init__(self):
        self.pinecone_service = PineconeService()
        self.llm = ChatGroq(
            api_key=Config.GROQ_API_KEY,
            model=Config.GROQ_MODEL,
            temperature=Config.GROQ_TEMPERATURE,
            streaming=True
        )
        
        # Define the prompt template
        self.prompt_template = ChatPromptTemplate.from_template(
            """You are an AI knowledge assistant that provides accurate answers using retrieved documents.

Task:
Answer the user's query using the retrieved context.

Constraints:
• Use only the provided context
• Do not hallucinate
• Respond "Insufficient data" if answer not found
• Provide a structured and clear response

Context: {context}
Question: {question}

Answer:"""
        )
    
    def format_docs(self, docs):
        """Format retrieved documents into context string."""
        return "\n\n".join(doc.page_content for doc in docs)
    
    def ask_question_stream(self, question: str, namespace: str):
        """
        Ask a question and stream the response.
        
        Args:
            question: User's question
            namespace: Session namespace for retrieval
        
        Yields:
            Chunks of the answer
        """
        try:
            logger.info(f"Processing question for namespace: {namespace}")
            
            # Get retriever for this session
            retriever = self.pinecone_service.get_retriever(namespace)
            
            # Build the RAG chain using Runnable API
            rag_chain = (
                {
                    "context": retriever | self.format_docs,
                    "question": RunnablePassthrough()
                }
                | self.prompt_template
                | self.llm
                | StrOutputParser()
            )
            
            # Stream the response
            for chunk in rag_chain.stream(question):
                yield chunk
                
        except Exception as e:
            logger.error(f"Error in RAG processing: {str(e)}")
            raise
