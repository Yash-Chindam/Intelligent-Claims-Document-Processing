"""
Datalab Client - Infrastructure Layer

Full integration with Datalab SDK for document parsing and extraction.
Uses marker_parse for OCR and marker_extract for structured extraction.

ALL document extraction is handled by Datalab - no local parsing.
Supports: PDF, DOCX, Images (JPG, PNG, TIFF), TXT, Excel
"""

import uuid
import asyncio
import logging
import os
import base64
from typing import List, Union, Optional, Dict, Any
from pathlib import Path

from src.core.entities import ExtractedDocument
from src.core.schemas import DocumentType, get_combined_schema
from src.core.exceptions import DocumentParseError

logger = logging.getLogger(__name__)


# Supported file extensions by Datalab
SUPPORTED_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".txt",
    ".jpg", ".jpeg", ".png", ".tiff", ".bmp",
    ".xlsx", ".xls", ".csv"
}


class DatalabClient:
    """
    Client for Datalab document processing.
    
    ALL document extraction is handled by Datalab:
    - marker_parse: OCR + text extraction for any format
    - marker_extract: Structured data extraction using schemas
    
    NO local fallback parsing - Datalab handles everything.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        max_polls: Optional[int] = None,
        poll_interval: Optional[float] = None
    ):
        """
        Initialize Datalab client.
        
        Args:
            api_key: Datalab API key (or set DATALAB_API_KEY env var)
            base_url: Datalab API base URL (or set DATALAB_BASE_URL env var)
            max_polls: Max polling attempts (or set DATALAB_MAX_POLLS env var)
            poll_interval: Seconds between polls (or set DATALAB_POLL_INTERVAL env var)
        """
        self._api_key = api_key or os.getenv("DATALAB_API_KEY")
        self._base_url = base_url or os.getenv("DATALAB_BASE_URL", "https://api.datalab.to")
        self._max_polls = max_polls or int(os.getenv("DATALAB_MAX_POLLS", "300"))
        self._poll_interval = poll_interval or float(os.getenv("DATALAB_POLL_INTERVAL", "2.0"))
        
        self._client = None
        self._workflow_id = None
        self._initialize_client()

    def _initialize_client(self):
        """Initialize Datalab SDK client."""
        try:
            # Import datalab SDK
            from datalab_sdk import DatalabClient as SDK
            
            if not self._api_key:
                logger.error(
                    "DATALAB_API_KEY not configured. "
                    "Set DATALAB_API_KEY environment variable."
                )
                raise DocumentParseError(
                    filename="config",
                    reason="DATALAB_API_KEY environment variable not set"
                )
            
            self._client = SDK(api_key=self._api_key)
            logger.info("Datalab client initialized successfully")
            
        except ImportError:
            logger.error(
                "datalab-sdk not installed. "
                "Install with: pip install datalab-sdk"
            )
            # Don't raise - allow placeholder mode for development

    async def create_workflow(self) -> str:
        """
        Create Datalab workflow for insurance document processing.
        
        Workflow steps:
        1. marker_parse - Extract text/OCR from any document format
        2. marker_extract - Extract structured data using insurance schemas
        
        Returns:
            Workflow ID
        """
        if not self._client:
            raise DocumentParseError(
                filename="workflow",
                reason="Datalab client not initialized. Check API key."
            )
        
        try:
            from datalab_sdk.models import WorkflowStep
            
            steps = [
                WorkflowStep(
                    unique_name="parse",
                    step_key="marker_parse",
                    settings={
                        "mode": "accurate",  # Best for handwriting
                        "paginate": True,
                        "output_format": "markdown",
                        "force_ocr": False,  # OCR only when needed
                        "extract_images": True  # Extract embedded images
                    }
                ),
                WorkflowStep(
                    unique_name="extract",
                    step_key="marker_extract",
                    settings={
                        "page_schema": get_combined_schema()
                    },
                    depends_on=["parse"]
                )
            ]
            
            workflow = self._client.create_workflow(
                name="Insurance Document Processor",
                steps=steps
            )
            
            self._workflow_id = workflow.id
            logger.info(f"Created Datalab workflow: {self._workflow_id}")
            return self._workflow_id
            
        except Exception as e:
            logger.error(f"Failed to create workflow: {e}")
            raise DocumentParseError(
                filename="workflow",
                reason=f"Failed to create Datalab workflow: {e}"
            )

    async def process_documents(
        self,
        file_paths: List[Union[str, Path]]
    ) -> List[ExtractedDocument]:
        """
        Process multiple documents through Datalab.
        
        ALL extraction is done by Datalab - sends files to API.
        
        Supports: PDF, DOCX, Images (JPG, PNG, TIFF), TXT, Excel
        
        Args:
            file_paths: List of document file paths
            
        Returns:
            List of ExtractedDocument entities with:
            - markdown_content: Parsed text from marker_parse
            - extracted_fields: Structured JSON from marker_extract
        """
        # Validate files exist
        validated_paths = []
        for file_path in file_paths:
            path = Path(file_path)
            if not path.exists():
                raise DocumentParseError(
                    filename=str(path),
                    reason=f"File not found: {path}"
                )
            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                logger.warning(f"Unsupported format {path.suffix}, will attempt anyway: {path.name}")
            validated_paths.append(path)
        
        # If no Datalab client, use placeholder for development
        if not self._client:
            logger.warning("Datalab client not available - using placeholder mode")
            return await self._placeholder_mode(validated_paths)
        
        try:
            # Ensure workflow exists
            if not self._workflow_id:
                await self.create_workflow()
            
            logger.info(f"Uploading {len(validated_paths)} files to Datalab...")
            
            # Upload files to Datalab
            files = self._client.upload_files([str(p) for p in validated_paths])
            
            logger.info(f"Starting Datalab workflow execution...")
            
            # Execute workflow
            from datalab_sdk.models import InputConfig
            
            input_config = InputConfig(
                file_urls=[f.reference for f in files]
            )
            
            execution = self._client.execute_workflow(
                self._workflow_id, 
                input_config
            )
            
            logger.info(f"Workflow execution started: {execution.id}")
            logger.info(f"Polling for results (max {self._max_polls} attempts)...")
            
            # Poll for results
            result = self._client.get_execution_status(
                execution.id,
                max_polls=self._max_polls,
                download_results=True
            )
            
            logger.info("Datalab processing complete!")
            
            # Parse results into ExtractedDocument entities
            return self._parse_datalab_results(result, validated_paths)
            
        except Exception as e:
            logger.error(f"Datalab processing failed: {e}")
            raise DocumentParseError(
                filename=str(file_paths),
                reason=f"Datalab processing failed: {e}"
            )

    async def process_single_document(
        self,
        file_path: Union[str, Path]
    ) -> ExtractedDocument:
        """Process a single document through Datalab."""
        results = await self.process_documents([file_path])
        return results[0] if results else None

    def _parse_datalab_results(
        self,
        datalab_result: Any,
        file_paths: List[Path]
    ) -> List[ExtractedDocument]:
        """Parse Datalab API results into ExtractedDocument entities."""
        documents = []
        
        # Handle different result structures from Datalab SDK
        results_list = []
        if hasattr(datalab_result, 'documents'):
            results_list = datalab_result.documents
        elif hasattr(datalab_result, 'results'):
            results_list = datalab_result.results
        elif isinstance(datalab_result, list):
            results_list = datalab_result
        else:
            results_list = [datalab_result] * len(file_paths)
        
        for idx, file_path in enumerate(file_paths):
            doc_result = results_list[idx] if idx < len(results_list) else {}
            
            # Handle different result formats
            if hasattr(doc_result, '__dict__'):
                doc_result = doc_result.__dict__
            
            # Get parsed markdown from marker_parse step
            markdown = ""
            if isinstance(doc_result, dict):
                markdown = (
                    doc_result.get("markdown") or 
                    doc_result.get("text") or 
                    doc_result.get("content") or
                    doc_result.get("parse", {}).get("markdown") or
                    ""
                )
            
            # Get extracted fields from marker_extract step
            extracted = {}
            if isinstance(doc_result, dict):
                extracted = (
                    doc_result.get("extracted") or 
                    doc_result.get("fields") or 
                    doc_result.get("extract", {}).get("fields") or
                    doc_result.get("data") or
                    {}
                )
            
            # Get page count
            page_count = 1
            if isinstance(doc_result, dict):
                page_count = doc_result.get("page_count", 1) or doc_result.get("pages", 1)
            
            # Get confidence score
            confidence = 1.0
            if isinstance(doc_result, dict):
                confidence = doc_result.get("confidence", 1.0) or 1.0
            
            # Get bounding boxes for citations
            bboxes = []
            if isinstance(doc_result, dict):
                bboxes = doc_result.get("bounding_boxes", []) or []
            
            # Detect document type from extracted fields
            doc_type = self._detect_document_type(extracted, file_path.name)
            
            documents.append(ExtractedDocument(
                id=str(uuid.uuid4()),
                filename=file_path.name,
                document_type=doc_type,
                markdown_content=markdown,
                extracted_fields=extracted,
                page_count=page_count,
                confidence_score=confidence,
                bounding_boxes=bboxes
            ))
            
            logger.info(f"Processed: {file_path.name} -> {doc_type.value} ({page_count} pages)")
        
        return documents

    def _detect_document_type(
        self,
        extracted_fields: Dict[str, Any],
        filename: str
    ) -> DocumentType:
        """Detect document type from Datalab extracted fields."""
        # Check document_type field extracted by Datalab
        doc_type_str = ""
        if isinstance(extracted_fields, dict):
            doc_type_str = str(extracted_fields.get("document_type", "")).lower()
        
        type_mapping = {
            "fnol": DocumentType.FNOL,
            "first notice": DocumentType.FNOL,
            "proof_of_loss": DocumentType.PROOF_OF_LOSS,
            "proof of loss": DocumentType.PROOF_OF_LOSS,
            "sworn": DocumentType.PROOF_OF_LOSS,
            "coverage": DocumentType.COVERAGE_POLICY,
            "policy": DocumentType.COVERAGE_POLICY,
            "declaration": DocumentType.COVERAGE_POLICY,
            "claims": DocumentType.CLAIMS_REPORT,
            "adjuster": DocumentType.CLAIMS_REPORT,
            "damage_photo": DocumentType.DAMAGE_PHOTO,
            "photo": DocumentType.DAMAGE_PHOTO,
            "estimate": DocumentType.REPAIR_ESTIMATE,
            "invoice": DocumentType.REPAIR_ESTIMATE,
            "police": DocumentType.POLICE_FIRE_REPORT,
            "fire_report": DocumentType.POLICE_FIRE_REPORT,
            "inventory": DocumentType.BUSINESS_INVENTORY,
            "financial": DocumentType.BUSINESS_INVENTORY,
        }
        
        # Check extracted document_type
        for key, dtype in type_mapping.items():
            if key in doc_type_str:
                return dtype
        
        # Fallback: check filename
        filename_lower = filename.lower()
        for key, dtype in type_mapping.items():
            if key.replace("_", "") in filename_lower.replace("_", "").replace("-", ""):
                return dtype
        
        # Check if image file -> likely damage photo
        ext = Path(filename).suffix.lower()
        if ext in [".jpg", ".jpeg", ".png", ".tiff", ".bmp"]:
            return DocumentType.DAMAGE_PHOTO
        
        return DocumentType.UNKNOWN

    async def _placeholder_mode(
        self,
        file_paths: List[Path]
    ) -> List[ExtractedDocument]:
        """
        Placeholder mode when Datalab SDK not available.
        
        Returns documents with raw file info.
        Actual extraction would happen via Datalab API.
        """
        documents = []
        
        for path in file_paths:
            logger.warning(f"PLACEHOLDER: {path.name} would be sent to Datalab for extraction")
            
            # Read text files only, others return placeholder
            content = ""
            if path.suffix.lower() in [".txt", ".csv"]:
                try:
                    content = path.read_text(encoding="utf-8")
                except:
                    content = f"[Could not read: {path.name}]"
            else:
                content = (
                    f"[PLACEHOLDER MODE]\n\n"
                    f"File: {path.name}\n"
                    f"Size: {path.stat().st_size} bytes\n"
                    f"Type: {path.suffix}\n\n"
                    f"This file would be sent to Datalab API for:\n"
                    f"1. marker_parse - OCR/text extraction\n"
                    f"2. marker_extract - Structured field extraction\n\n"
                    f"Set DATALAB_API_KEY and install datalab-sdk to enable."
                )
            
            doc_type = self._guess_doc_type_from_name(path.name)
            
            documents.append(ExtractedDocument(
                id=str(uuid.uuid4()),
                filename=path.name,
                document_type=doc_type,
                markdown_content=content,
                extracted_fields={
                    "placeholder": True,
                    "document_type": doc_type.value,
                    "message": "Install datalab-sdk and set DATALAB_API_KEY"
                },
                confidence_score=0.0  # Zero confidence = placeholder
            ))
        
        return documents

    def _guess_doc_type_from_name(self, filename: str) -> DocumentType:
        """Guess document type from filename."""
        name = filename.lower()
        
        if "fnol" in name or "notice" in name:
            return DocumentType.FNOL
        elif "proof" in name or "sworn" in name:
            return DocumentType.PROOF_OF_LOSS
        elif "policy" in name or "coverage" in name or "declaration" in name:
            return DocumentType.COVERAGE_POLICY
        elif "claim" in name or "adjuster" in name or "report" in name:
            return DocumentType.CLAIMS_REPORT
        elif any(ext in name for ext in [".jpg", ".jpeg", ".png", ".tiff"]):
            return DocumentType.DAMAGE_PHOTO
        elif "photo" in name or "image" in name or "damage" in name:
            return DocumentType.DAMAGE_PHOTO
        elif "estimate" in name or "invoice" in name or "quote" in name:
            return DocumentType.REPAIR_ESTIMATE
        elif "police" in name or "fire" in name:
            return DocumentType.POLICE_FIRE_REPORT
        elif "inventory" in name or "asset" in name:
            return DocumentType.BUSINESS_INVENTORY
        
        return DocumentType.UNKNOWN
