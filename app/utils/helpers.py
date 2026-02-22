"""
Helper utilities for the application.
"""
import uuid
import os


def generate_session_id() -> str:
    """Generate a unique session ID."""
    return str(uuid.uuid4())


def validate_pdf_file(file) -> tuple[bool, str]:
    """
    Validate uploaded PDF file.
    
    Args:
        file: Uploaded file object
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not file:
        return False, "No file provided"
    
    if file.filename == '':
        return False, "No file selected"
    
    # Check file extension
    if not file.filename.lower().endswith('.pdf'):
        return False, "Only PDF files are allowed"
    
    # Check MIME type
    if file.content_type != 'application/pdf':
        return False, "Invalid file type. Must be PDF"
    
    return True, ""


def cleanup_temp_file(filepath: str) -> None:
    """
    Safely delete a temporary file.
    
    Args:
        filepath: Path to the file to delete
    """
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception:
        pass  # Silently ignore cleanup errors
