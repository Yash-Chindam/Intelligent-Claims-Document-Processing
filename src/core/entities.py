"""
Domain Entities for Claims Agent v2

Updated for Datalab + LangGraph architecture.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime

from .schemas import DocumentType


@dataclass
class ExtractedDocument:
    """
    Document extracted by Datalab.
    
    Contains both structured JSON and raw markdown.
    """
    id: str
    filename: str
    document_type: DocumentType
    
    # Datalab outputs
    markdown_content: str  # Clean text from marker_parse
    extracted_fields: Dict[str, Any]  # Structured JSON from marker_extract
    
    # Metadata
    page_count: int = 1
    confidence_score: float = 1.0
    bounding_boxes: List[Dict] = field(default_factory=list)  # For citations
    
    # Processing metadata
    created_at: datetime = field(default_factory=datetime.now)
    raw_bytes: Optional[bytes] = None


@dataclass
class DocumentSummary:
    """
    Summary of a single document (STRICT MODE).
    
    Contains ONLY information from the document itself.
    No external data, no assumptions.
    """
    document_id: str
    document_name: str
    document_type: DocumentType
    
    # Summary content
    summary: str
    key_points: List[str] = field(default_factory=list)
    
    # Extracted fields for reference
    extracted_fields: Dict[str, Any] = field(default_factory=dict)
    
    # Audit trail
    confidence_score: float = 1.0
    missing_fields: List[str] = field(default_factory=list)  # Fields expected but not found


@dataclass
class ClaimMetadata:
    """
    Claim master data from the claims system.
    
    This is external data NOT from documents.
    Used for full claim notes generation.
    """
    claim_number: str
    policy_number: str
    
    # FNOL data
    date_of_loss: Optional[str] = None
    reported_date: Optional[str] = None
    cause_of_loss: Optional[str] = None
    
    # Parties
    insured_name: Optional[str] = None
    adjuster_name: Optional[str] = None
    
    # Financials
    reserve_amount: Optional[float] = None
    paid_amount: Optional[float] = None
    
    # Status
    claim_status: str = "open"
    
    # History
    notes_history: List[Dict] = field(default_factory=list)
    
    # Coverage
    coverage_verified: bool = False
    deductible: Optional[float] = None


@dataclass
class ClaimNotes:
    """
    Full claim notes (FULL MODE).
    
    Combines document summaries with claim metadata.
    This is the comprehensive narrative for adjusters.
    """
    claim_number: str
    
    # Document analysis
    documents_reviewed: List[DocumentSummary]
    total_documents: int
    
    # Consolidated narrative
    claim_overview: str
    document_summary: str  # Combined summary of all docs
    
    # Financial summary
    financial_summary: Dict[str, Any] = field(default_factory=dict)
    
    # Key information
    key_findings: List[str] = field(default_factory=list)
    missing_information: List[str] = field(default_factory=list)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    generated_by: str = "claims_agent_v2"


@dataclass 
class ClaimsAgentOutput:
    """
    Final output from the claims agent.
    
    Contains both document-only summaries and full claim notes.
    """
    claim_number: str
    
    # All extracted documents
    extracted_documents: List[ExtractedDocument]
    
    # Document-only summaries (strict mode)
    document_summaries: List[DocumentSummary]
    
    # Full claim notes (with metadata)
    claim_notes: Optional[ClaimNotes] = None
    
    # Processing status
    processing_complete: bool = False
    errors: List[str] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.now)
