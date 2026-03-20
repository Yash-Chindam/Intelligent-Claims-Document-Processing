"""
Summarize Documents Node (STRICT MODE)

Generates summaries for each document using ONLY document content.
NO assumptions, NO external data.
"""

import logging
from typing import Dict, Any, List
import json

from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.core.entities import ExtractedDocument, DocumentSummary
from src.application.graph_state import ClaimsAgentState

logger = logging.getLogger(__name__)


DOCUMENT_SUMMARY_SYSTEM_PROMPT = """You are an insurance document analyst specializing in commercial property claims.

## STRICT RULES
1. Use ONLY information present in the document
2. Do NOT infer or assume any information
3. Do NOT add external knowledge
4. If information is missing, explicitly state "Not mentioned in document"
5. Be factual and objective

## OUTPUT FORMAT
Respond in valid JSON:
{
    "summary": "2-3 paragraph summary of document content",
    "key_points": ["point 1", "point 2", "point 3"],
    "missing_fields": ["field 1 not found", "field 2 not found"]
}"""


DOCUMENT_SUMMARY_TEMPLATE = """Analyze this insurance document and provide a strict summary.

## Document Information
- **Filename:** {filename}
- **Document Type:** {document_type}

## Extracted Fields (from OCR)
```json
{extracted_fields}
```

## Document Text Content
{markdown_content}

---
Provide your analysis following the strict rules."""


async def summarize_single_document(
    llm: AzureChatOpenAI,
    doc: ExtractedDocument
) -> DocumentSummary:
    """Summarize a single document."""
    
    # Build prompt
    human_message = DOCUMENT_SUMMARY_TEMPLATE.format(
        filename=doc.filename,
        document_type=doc.document_type.value,
        extracted_fields=json.dumps(doc.extracted_fields, indent=2, default=str),
        markdown_content=doc.markdown_content[:10000]  # Truncate for context
    )
    
    messages = [
        SystemMessage(content=DOCUMENT_SUMMARY_SYSTEM_PROMPT),
        HumanMessage(content=human_message)
    ]
    
    try:
        response = await llm.ainvoke(messages)
        result = json.loads(response.content)
        
        return DocumentSummary(
            document_id=doc.id,
            document_name=doc.filename,
            document_type=doc.document_type,
            summary=result.get("summary", ""),
            key_points=result.get("key_points", []),
            extracted_fields=doc.extracted_fields,
            missing_fields=result.get("missing_fields", []),
            confidence_score=doc.confidence_score
        )
    except Exception as e:
        logger.error(f"Failed to summarize {doc.filename}: {e}")
        return DocumentSummary(
            document_id=doc.id,
            document_name=doc.filename,
            document_type=doc.document_type,
            summary=f"Error summarizing document: {str(e)}",
            key_points=[],
            extracted_fields=doc.extracted_fields,
            confidence_score=0.0
        )


async def summarize_documents_node(state: ClaimsAgentState) -> Dict[str, Any]:
    """
    Summarize all extracted documents (STRICT MODE).
    
    This node:
    1. Takes extracted documents from state
    2. Generates individual summaries for each
    3. Uses ONLY document content - no external data
    
    Args:
        state: Current graph state
        
    Returns:
        State updates with document_summaries
    """
    import os
    
    logger.info(f"Summarizing {len(state['extracted_documents'])} documents")
    
    # Initialize LLM
    llm = AzureChatOpenAI(
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
        azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4"),
        temperature=0.1,  # Low temperature for factual output
    )
    
    summaries: List[DocumentSummary] = []
    errors: List[str] = []
    
    for doc in state["extracted_documents"]:
        try:
            summary = await summarize_single_document(llm, doc)
            summaries.append(summary)
            logger.info(f"Summarized: {doc.filename}")
        except Exception as e:
            error_msg = f"Failed to summarize {doc.filename}: {e}"
            logger.error(error_msg)
            errors.append(error_msg)
    
    return {
        "document_summaries": summaries,
        "current_step": "summarization_complete",
        "summarization_complete": True,
        "errors": errors
    }
