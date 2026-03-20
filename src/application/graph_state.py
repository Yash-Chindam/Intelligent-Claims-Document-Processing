"""
LangGraph State Definition

Defines the state that flows through the claims agent graph.
"""

from typing import TypedDict, List, Optional, Annotated
from operator import add

from src.core.entities import (
    ExtractedDocument,
    DocumentSummary,
    ClaimMetadata,
    ClaimNotes,
)


class ClaimsAgentState(TypedDict):
    """
    State for the Claims Agent LangGraph.
    
    This state flows through all nodes in the graph.
    """
    
    # Input
    claim_number: str
    document_paths: List[str]
    claim_metadata: Optional[ClaimMetadata]
    
    # After extraction
    extracted_documents: Annotated[List[ExtractedDocument], add]
    
    # After document summarization (strict mode)
    document_summaries: Annotated[List[DocumentSummary], add]
    
    # After claim notes generation (full mode)
    claim_notes: Optional[ClaimNotes]
    
    # Processing status
    current_step: str
    errors: Annotated[List[str], add]
    
    # Flags
    extraction_complete: bool
    summarization_complete: bool
    notes_complete: bool
