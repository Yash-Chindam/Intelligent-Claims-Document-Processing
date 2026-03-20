"""
Generate Claim Notes Node (FULL MODE)

Creates comprehensive claim notes combining:
- All document summaries
- Claim metadata (if provided)
- Timeline of events
"""

import logging
from typing import Dict, Any
import json
from datetime import datetime

from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.core.entities import ClaimNotes, ClaimMetadata
from src.application.graph_state import ClaimsAgentState

logger = logging.getLogger(__name__)


CLAIM_NOTES_SYSTEM_PROMPT = """You are a senior claims analyst for commercial property insurance.

## YOUR TASK
Create comprehensive claim notes that synthesize all document information and claim metadata.

## OUTPUT FORMAT
Write professional claim notes with these sections:

1. **CLAIM OVERVIEW** - One paragraph summary of the entire claim
2. **DOCUMENTS REVIEWED** - List of documents analyzed
3. **CHRONOLOGY** - Timeline of events based on documents
4. **DAMAGE SUMMARY** - What was damaged, extent of damage
5. **FINANCIAL SUMMARY** - Claimed amounts, estimates, coverage analysis
6. **KEY FINDINGS** - Most important facts from documents
7. **MISSING INFORMATION** - What's needed but not in documents

Be thorough but concise. Use bullet points where appropriate."""


CLAIM_NOTES_TEMPLATE = """Generate comprehensive claim notes for this commercial property claim.

## Claim Information
- **Claim Number:** {claim_number}
- **Policy Number:** {policy_number}
- **Insured:** {insured_name}
- **Date of Loss:** {date_of_loss}
- **Cause of Loss:** {cause_of_loss}
- **Claim Status:** {claim_status}

## Documents Reviewed ({doc_count} documents)
{document_list}

## Individual Document Summaries
{document_summaries}

---
Please generate comprehensive claim notes following the format specified."""


def format_document_summaries(summaries) -> str:
    """Format document summaries for the prompt."""
    formatted = []
    for i, summary in enumerate(summaries, 1):
        formatted.append(f"""
### Document {i}: {summary.document_name}
**Type:** {summary.document_type.value}
**Summary:** {summary.summary}
**Key Points:**
{chr(10).join(f'- {point}' for point in summary.key_points)}
""")
    return "\n".join(formatted)


async def generate_claim_notes_node(state: ClaimsAgentState) -> Dict[str, Any]:
    """
    Generate full claim notes (FULL MODE).
    
    This node:
    1. Takes all document summaries
    2. Combines with claim metadata (if available)
    3. Creates comprehensive claim narrative
    
    Args:
        state: Current graph state
        
    Returns:
        State updates with claim_notes
    """
    import os
    
    logger.info(f"Generating claim notes for {state['claim_number']}")
    
    # Get claim metadata (or use defaults)
    metadata = state.get("claim_metadata") or ClaimMetadata(
        claim_number=state["claim_number"],
        policy_number="Unknown"
    )
    
    # Initialize LLM
    llm = AzureChatOpenAI(
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
        azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4"),
        temperature=0.2,
    )
    
    # Build prompt
    document_list = "\n".join([
        f"- {s.document_name} ({s.document_type.value})"
        for s in state["document_summaries"]
    ])
    
    human_message = CLAIM_NOTES_TEMPLATE.format(
        claim_number=state["claim_number"],
        policy_number=metadata.policy_number,
        insured_name=metadata.insured_name or "Not specified",
        date_of_loss=metadata.date_of_loss or "Not specified",
        cause_of_loss=metadata.cause_of_loss or "Not specified",
        claim_status=metadata.claim_status,
        doc_count=len(state["document_summaries"]),
        document_list=document_list,
        document_summaries=format_document_summaries(state["document_summaries"])
    )
    
    messages = [
        SystemMessage(content=CLAIM_NOTES_SYSTEM_PROMPT),
        HumanMessage(content=human_message)
    ]
    
    try:
        response = await llm.ainvoke(messages)
        notes_content = response.content
        
        # Extract key findings from document summaries
        all_key_points = []
        all_missing = []
        for summary in state["document_summaries"]:
            all_key_points.extend(summary.key_points[:3])
            all_missing.extend(summary.missing_fields)
        
        claim_notes = ClaimNotes(
            claim_number=state["claim_number"],
            documents_reviewed=state["document_summaries"],
            total_documents=len(state["document_summaries"]),
            claim_overview=notes_content.split("**DOCUMENTS REVIEWED**")[0].replace("**CLAIM OVERVIEW**", "").strip() if "**DOCUMENTS REVIEWED**" in notes_content else notes_content[:500],
            document_summary=notes_content,
            key_findings=list(set(all_key_points))[:10],
            missing_information=list(set(all_missing))
        )
        
        logger.info(f"Generated claim notes for {state['claim_number']}")
        
        return {
            "claim_notes": claim_notes,
            "current_step": "notes_complete",
            "notes_complete": True,
            "errors": []
        }
        
    except Exception as e:
        logger.error(f"Failed to generate claim notes: {e}")
        return {
            "claim_notes": None,
            "current_step": "notes_failed",
            "notes_complete": False,
            "errors": [f"Claim notes generation error: {str(e)}"]
        }
