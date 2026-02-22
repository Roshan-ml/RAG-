"""
Flask routes for RAG application.
"""
from flask import render_template, request, jsonify, session, Response
from app.services.pdf_loader import PDFLoaderService
from app.services.rag_service import RAGService
from app.utils.helpers import generate_session_id, validate_pdf_file, cleanup_temp_file
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# Initialize services
pdf_loader = PDFLoaderService()
rag_service = RAGService()


def register_routes(app):
    """Register all application routes."""
    
    @app.route('/')
    def index():
        """Render the main UI page."""
        return render_template('index.html')
    
    @app.route('/health')
    def health():
        """Health check endpoint for Render."""
        return jsonify({"status": "ok"})
    
    @app.route('/upload', methods=['POST'])
    def upload():
        """
        Handle PDF upload and processing.
        
        Flow:
        1. Generate or retrieve session_id
        2. Validate uploaded files
        3. Process PDFs
        4. Generate embeddings
        5. Upsert to Pinecone with namespace=session_id
        """
        try:
            # Get or create session ID
            if 'session_id' not in session:
                session['session_id'] = generate_session_id()
            
            session_id = session['session_id']
            logger.info(f"Processing upload for session: {session_id}")
            
            # Check if files were uploaded
            if 'files' not in request.files:
                return jsonify({"error": "No files provided"}), 400
            
            files = request.files.getlist('files')
            
            if not files or len(files) == 0:
                return jsonify({"error": "No files selected"}), 400
            
            # Validate all files
            for file in files:
                is_valid, error_msg = validate_pdf_file(file)
                if not is_valid:
                    return jsonify({"error": error_msg}), 400
            
            # Process PDFs
            logger.info(f"Processing {len(files)} PDF files")
            chunks, temp_filepaths = pdf_loader.process_multiple_pdfs(files)
            
            # Upsert to Pinecone
            logger.info(f"Upserting {len(chunks)} chunks to Pinecone")
            rag_service.pinecone_service.upsert_documents(chunks, session_id)
            
            # Clean up temporary files
            for temp_path in temp_filepaths:
                cleanup_temp_file(temp_path)
            
            logger.info(f"Successfully processed {len(files)} files")
            
            return jsonify({
                "success": True,
                "message": f"Successfully processed {len(files)} PDF(s)",
                "chunks": len(chunks),
                "session_id": session_id
            })
            
        except Exception as e:
            logger.error(f"Error in upload: {str(e)}")
            return jsonify({"error": f"Upload failed: {str(e)}"}), 500
    
    @app.route('/ask', methods=['POST'])
    def ask():
        """
        Handle question answering with streaming.
        
        Flow:
        1. Validate question
        2. Retrieve from Pinecone (namespace=session_id)
        3. Run RAG chain
        4. Stream response using SSE
        """
        try:
            # Check session
            if 'session_id' not in session:
                return jsonify({"error": "No session found. Please upload PDFs first."}), 400
            
            session_id = session['session_id']
            
            # Get question
            data = request.get_json()
            if not data or 'question' not in data:
                return jsonify({"error": "No question provided"}), 400
            
            question = data['question'].strip()
            
            if not question:
                return jsonify({"error": "Question cannot be empty"}), 400
            
            logger.info(f"Processing question for session: {session_id}")
            
            # Stream the response
            def generate():
                try:
                    for chunk in rag_service.ask_question_stream(question, session_id):
                        yield f"data: {chunk}\n\n"
                    yield "data: [DONE]\n\n"
                except Exception as e:
                    logger.error(f"Error in streaming: {str(e)}")
                    yield f"data: Error: {str(e)}\n\n"
            
            return Response(
                generate(),
                mimetype='text/event-stream',
                headers={
                    'Cache-Control': 'no-cache',
                    'X-Accel-Buffering': 'no'
                }
            )
            
        except Exception as e:
            logger.error(f"Error in ask: {str(e)}")
            return jsonify({"error": f"Question processing failed: {str(e)}"}), 500
