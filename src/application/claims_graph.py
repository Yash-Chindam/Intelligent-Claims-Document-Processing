"""
Claims Agent LangGraph

Main graph definition connecting all nodes:
Extract → Summarize → Claim Notes
"""

import logging
from typing import Optional

from langgraph.graph import StateGraph, END

from src.core.entities import ClaimMetadata, ClaimsAgentOutput
from src.application.graph_state import ClaimsAgentState
from src.application.nodes import (
    extract_documents_node,
    summarize_documents_node,
    generate_claim_notes_node,
)

logger = logging.getLogger(__name__)


def should_continue_after_extraction(state: ClaimsAgentState) -> str:
    """Determine next step after extraction."""
    if state.get("extraction_complete") and state.get("extracted_documents"):
        return "summarize"
    return "end"


def should_continue_after_summarization(state: ClaimsAgentState) -> str:
    """Determine next step after summarization."""
    if state.get("summarization_complete") and state.get("document_summaries"):
        return "generate_notes"
    return "end"


def create_claims_graph() -> StateGraph:
    """
    Create the Claims Agent LangGraph.
    
    Flow:
    1. extract_documents - Parse docs with Datalab
    2. summarize_documents - Generate per-doc summaries (STRICT)
    3. generate_claim_notes - Create full claim notes (FULL)
    
    Returns:
        Compiled LangGraph
    """
    # Create graph with state schema
    graph = StateGraph(ClaimsAgentState)
    
    # Add nodes
    graph.add_node("extract", extract_documents_node)
    graph.add_node("summarize", summarize_documents_node)
    graph.add_node("generate_notes", generate_claim_notes_node)
    
    # Set entry point
    graph.set_entry_point("extract")
    
    # Add edges with conditions
    graph.add_conditional_edges(
        "extract",
        should_continue_after_extraction,
        {
            "summarize": "summarize",
            "end": END
        }
    )
    
    graph.add_conditional_edges(
        "summarize",
        should_continue_after_summarization,
        {
            "generate_notes": "generate_notes",
            "end": END
        }
    )
    
    # Final node goes to END
    graph.add_edge("generate_notes", END)
    
    return graph.compile()


class ClaimsAgent:
    """
    High-level Claims Agent API.
    
    Wraps the LangGraph for easy usage.
    """
    
    def __init__(self):
        """Initialize the claims agent."""
        self._graph = create_claims_graph()
        logger.info("Claims Agent initialized")
    
    async def process_claim(
        self,
        claim_number: str,
        document_paths: list[str],
        claim_metadata: Optional[ClaimMetadata] = None
    ) -> ClaimsAgentOutput:
        """
        Process a complete claim through the agent.
        
        Args:
            claim_number: Unique claim identifier
            document_paths: List of paths to claim documents
            claim_metadata: Optional claim master data
            
        Returns:
            ClaimsAgentOutput with all results
        """
        logger.info(f"Processing claim {claim_number} with {len(document_paths)} documents")
        
        # Initialize state
        initial_state: ClaimsAgentState = {
            "claim_number": claim_number,
            "document_paths": document_paths,
            "claim_metadata": claim_metadata,
            "extracted_documents": [],
            "document_summaries": [],
            "claim_notes": None,
            "current_step": "starting",
            "errors": [],
            "extraction_complete": False,
            "summarization_complete": False,
            "notes_complete": False,
        }
        
        # Run graph
        final_state = await self._graph.ainvoke(initial_state)
        
        # Build output
        output = ClaimsAgentOutput(
            claim_number=claim_number,
            extracted_documents=final_state.get("extracted_documents", []),
            document_summaries=final_state.get("document_summaries", []),
            claim_notes=final_state.get("claim_notes"),
            processing_complete=final_state.get("notes_complete", False),
            errors=final_state.get("errors", [])
        )
        
        logger.info(f"Completed processing claim {claim_number}")
        return output
    
    async def extract_only(
        self,
        claim_number: str,
        document_paths: list[str]
    ) -> list:
        """Extract documents without summarization."""
        from src.application.nodes.extract_documents import get_datalab_client
        
        client = get_datalab_client()
        return await client.process_documents(document_paths)
    
    async def summarize_only(
        self,
        claim_number: str,
        document_paths: list[str]
    ) -> list:
        """
        Extract and summarize documents only (no claim notes).
        
        Returns document-level summaries using STRICT mode.
        """
        initial_state: ClaimsAgentState = {
            "claim_number": claim_number,
            "document_paths": document_paths,
            "claim_metadata": None,
            "extracted_documents": [],
            "document_summaries": [],
            "claim_notes": None,
            "current_step": "starting",
            "errors": [],
            "extraction_complete": False,
            "summarization_complete": False,
            "notes_complete": False,
        }
        
        # Run extraction
        extract_result = await extract_documents_node(initial_state)
        initial_state.update(extract_result)
        
        # Run summarization
        summary_result = await summarize_documents_node(initial_state)
        
        return summary_result.get("document_summaries", [])
