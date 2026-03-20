"""
Domain Exceptions for Claims Agent

Custom exceptions for domain-specific error handling.
"""


class ClaimsAgentError(Exception):
    """Base exception for all claims agent errors."""
    
    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class DocumentParseError(ClaimsAgentError):
    """Raised when document parsing fails."""
    
    def __init__(self, filename: str, reason: str, details: dict = None):
        message = f"Failed to parse document '{filename}': {reason}"
        super().__init__(message, details)
        self.filename = filename
        self.reason = reason


class SummarizationError(ClaimsAgentError):
    """Raised when summarization fails."""
    
    def __init__(self, document_id: str, reason: str, details: dict = None):
        message = f"Failed to summarize document '{document_id}': {reason}"
        super().__init__(message, details)
        self.document_id = document_id
        self.reason = reason


class DocumentNotFoundError(ClaimsAgentError):
    """Raised when a document file is not found."""
    
    def __init__(self, file_path: str):
        message = f"Document not found: {file_path}"
        super().__init__(message)
        self.file_path = file_path


class UnsupportedFormatError(ClaimsAgentError):
    """Raised when document format is not supported."""
    
    def __init__(self, filename: str, format: str, supported_formats: list):
        message = f"Unsupported format '{format}' for file '{filename}'. Supported: {supported_formats}"
        super().__init__(message)
        self.filename = filename
        self.format = format
        self.supported_formats = supported_formats
