"""
Extract Documents Node

Uses Datalab to parse and extract structured data from documents.
"""

import logging
from typing import Dict, Any
from pathlib import Path

from src.infrastructure.datalabs_client import DatalabClient
from src.application.graph_state import ClaimsAgentState

logger = logging.getLogger(__name__)


# Singleton client instance
_datalab_client: DatalabClient = None


def get_datalab_client() -> DatalabClient:
    """Get or create Datalab client singleton."""
    global _datalab_client
    if _datalab_client is None:
        _datalab_client = DatalabClient()
    return _datalab_client


async def extract_documents_node(state: ClaimsAgentState) -> Dict[str, Any]:
    """
    Extract documents using Datalab.
    
    This node:
    1. Takes document paths from state
    2. Sends them to Datalab for processing
    3. Returns extracted documents with markdown + structured JSON
    
    Args:
        state: Current graph state
        
    Returns:
        State updates with extracted_documents
    """
    logger.info(f"Extracting {len(state['document_paths'])} documents for claim {state['claim_number']}")
    
    try:
        client = get_datalab_client()
        
        # Process all documents through Datalab
        extracted_docs = await client.process_documents(state["document_paths"])
        
        logger.info(f"Successfully extracted {len(extracted_docs)} documents")
        
        return {
            "extracted_documents": extracted_docs,
            "current_step": "extraction_complete",
            "extraction_complete": True,
            "errors": []
        }
        
    except Exception as e:
        logger.error(f"Document extraction failed: {e}")
        return {
            "extracted_documents": [],
            "current_step": "extraction_failed",
            "extraction_complete": False,
            "errors": [f"Extraction error: {str(e)}"]
        }
