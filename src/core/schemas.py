"""
Insurance Document Schemas for Datalab Extraction

US Commercial Property Insurance - 8 Document Types
These schemas are used with Datalab's marker_extract step.
"""

from enum import Enum
from typing import Dict, Any


class DocumentType(Enum):
    """Supported document types for commercial property claims."""
    
    # Core Documents
    FNOL = "fnol"
    PROOF_OF_LOSS = "proof_of_loss"
    COVERAGE_POLICY = "coverage_policy"
    CLAIMS_REPORT = "claims_report"
    
    # Supporting Documents
    DAMAGE_PHOTO = "damage_photo"
    REPAIR_ESTIMATE = "repair_estimate"
    POLICE_FIRE_REPORT = "police_fire_report"
    BUSINESS_INVENTORY = "business_inventory"
    
    # Generic fallback
    UNKNOWN = "unknown"


# =============================================================================
# CORE DOCUMENT SCHEMAS (4)
# =============================================================================

FNOL_SCHEMA: Dict[str, Any] = {
    "document_type": {
        "type": "string",
        "description": "Always 'fnol' - First Notice of Loss",
        "enum": ["fnol"]
    },
    "policy_number": {
        "type": "string",
        "description": "Policy identifier (e.g., CPP-2024-12345)"
    },
    "insured_name": {
        "type": "string",
        "description": "Name of the policyholder/business"
    },
    "insured_contact": {
        "type": "object",
        "description": "Contact details",
        "properties": {
            "phone": {"type": "string"},
            "email": {"type": "string"},
            "address": {"type": "string"}
        }
    },
    "date_of_loss": {
        "type": "string",
        "description": "Date when incident occurred (YYYY-MM-DD)"
    },
    "time_of_loss": {
        "type": "string",
        "description": "Time of incident (HH:MM)"
    },
    "loss_location": {
        "type": "object",
        "description": "Location where loss occurred",
        "properties": {
            "street": {"type": "string"},
            "city": {"type": "string"},
            "state": {"type": "string"},
            "zip": {"type": "string"}
        }
    },
    "loss_description": {
        "type": "string",
        "description": "Narrative description of what happened"
    },
    "cause_of_loss": {
        "type": "string",
        "description": "Primary cause: fire, water, wind, theft, vandalism, etc."
    },
    "reported_by": {
        "type": "string",
        "description": "Name of person reporting the loss"
    },
    "report_date": {
        "type": "string",
        "description": "Date when loss was reported (YYYY-MM-DD)"
    },
    "emergency_services_called": {
        "type": "boolean",
        "description": "Whether fire dept, police, etc. were called"
    },
    "estimated_damage": {
        "type": "number",
        "description": "Initial damage estimate in USD"
    }
}


PROOF_OF_LOSS_SCHEMA: Dict[str, Any] = {
    "document_type": {
        "type": "string",
        "enum": ["proof_of_loss"]
    },
    "policy_number": {"type": "string"},
    "claim_number": {
        "type": "string",
        "description": "Assigned claim number"
    },
    "date_of_loss": {"type": "string"},
    "cause_of_loss": {"type": "string"},
    "building_damage": {
        "type": "object",
        "properties": {
            "description": {"type": "string"},
            "repair_cost": {"type": "number"}
        }
    },
    "contents_damage": {
        "type": "object",
        "properties": {
            "items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "item_name": {"type": "string"},
                        "quantity": {"type": "number"},
                        "value": {"type": "number"}
                    }
                }
            },
            "total_value": {"type": "number"}
        }
    },
    "business_personal_property": {
        "type": "object",
        "properties": {
            "equipment": {"type": "array"},
            "inventory": {"type": "array"},
            "total_value": {"type": "number"}
        }
    },
    "business_income_loss": {
        "type": "number",
        "description": "Lost revenue due to business interruption"
    },
    "total_claimed_amount": {
        "type": "number",
        "description": "Sum of all claimed amounts"
    },
    "supporting_docs_list": {
        "type": "array",
        "description": "List of attached supporting documents"
    },
    "sworn_signature": {
        "type": "boolean",
        "description": "Whether sworn statement is signed"
    },
    "notary_details": {
        "type": "object",
        "properties": {
            "notary_name": {"type": "string"},
            "notary_date": {"type": "string"},
            "seal_present": {"type": "boolean"}
        }
    }
}


COVERAGE_POLICY_SCHEMA: Dict[str, Any] = {
    "document_type": {
        "type": "string",
        "enum": ["coverage_policy"]
    },
    "policy_number": {"type": "string"},
    "policy_type": {
        "type": "string",
        "description": "Commercial Property, BOP, etc."
    },
    "insured_name": {"type": "string"},
    "insured_locations": {
        "type": "array",
        "description": "List of covered property addresses",
        "items": {
            "type": "object",
            "properties": {
                "location_number": {"type": "string"},
                "address": {"type": "string"},
                "building_description": {"type": "string"}
            }
        }
    },
    "effective_date": {"type": "string"},
    "expiration_date": {"type": "string"},
    "coverage_a_building": {
        "type": "number",
        "description": "Building coverage limit"
    },
    "coverage_b_personal_property": {
        "type": "number",
        "description": "Business personal property limit"
    },
    "coverage_c_business_income": {
        "type": "number",
        "description": "Business income coverage limit"
    },
    "deductible": {"type": "number"},
    "covered_perils": {
        "type": "array",
        "description": "List of covered perils: fire, wind, water, theft, etc."
    },
    "exclusions": {
        "type": "array",
        "description": "Excluded perils: flood, earthquake, etc."
    },
    "endorsements": {
        "type": "array",
        "description": "Special policy modifications"
    },
    "coinsurance_percentage": {
        "type": "number",
        "description": "80, 90, or 100 percent"
    }
}


CLAIMS_REPORT_SCHEMA: Dict[str, Any] = {
    "document_type": {
        "type": "string",
        "enum": ["claims_report"]
    },
    "claim_number": {"type": "string"},
    "policy_number": {"type": "string"},
    "claimant_name": {"type": "string"},
    "adjuster_name": {"type": "string"},
    "inspection_date": {"type": "string"},
    "damage_assessment": {
        "type": "object",
        "properties": {
            "building_damage": {"type": "string"},
            "contents_damage": {"type": "string"},
            "structural_issues": {"type": "string"},
            "photos_reviewed": {"type": "number"}
        }
    },
    "cause_determination": {
        "type": "string",
        "description": "Confirmed cause of loss"
    },
    "repair_estimates": {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "vendor": {"type": "string"},
                "scope": {"type": "string"},
                "amount": {"type": "number"}
            }
        }
    },
    "coverage_analysis": {
        "type": "object",
        "properties": {
            "covered_amount": {"type": "number"},
            "deductible_applied": {"type": "number"},
            "depreciation": {"type": "number"}
        }
    },
    "approved_amount": {"type": "number"},
    "claim_status": {
        "type": "string",
        "enum": ["open", "pending", "approved", "denied", "closed"]
    },
    "payment_details": {
        "type": "object",
        "properties": {
            "payee": {"type": "string"},
            "check_number": {"type": "string"},
            "payment_date": {"type": "string"},
            "amount": {"type": "number"}
        }
    }
}


# =============================================================================
# SUPPORTING DOCUMENT SCHEMAS (4)
# =============================================================================

DAMAGE_PHOTO_SCHEMA: Dict[str, Any] = {
    "document_type": {
        "type": "string",
        "enum": ["damage_photo"]
    },
    "capture_date": {"type": "string"},
    "location_in_property": {
        "type": "string",
        "description": "Room, area, or exterior location"
    },
    "damage_type_shown": {
        "type": "string",
        "description": "Water damage, fire damage, structural, etc."
    },
    "description": {
        "type": "string",
        "description": "What the photo shows"
    },
    "before_or_after": {
        "type": "string",
        "enum": ["before_loss", "after_loss", "during_repair", "after_repair"]
    },
    "photographer": {"type": "string"},
    "handwritten_notes": {
        "type": "string",
        "description": "Any handwritten annotations on the photo"
    }
}


REPAIR_ESTIMATE_SCHEMA: Dict[str, Any] = {
    "document_type": {
        "type": "string",
        "enum": ["repair_estimate", "invoice"]
    },
    "vendor_name": {"type": "string"},
    "vendor_contact": {
        "type": "object",
        "properties": {
            "phone": {"type": "string"},
            "email": {"type": "string"},
            "license_number": {"type": "string"}
        }
    },
    "estimate_date": {"type": "string"},
    "work_description": {"type": "string"},
    "line_items": {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "description": {"type": "string"},
                "quantity": {"type": "number"},
                "unit_price": {"type": "number"},
                "total": {"type": "number"},
                "category": {
                    "type": "string",
                    "enum": ["material", "labor", "equipment", "other"]
                }
            }
        }
    },
    "subtotal": {"type": "number"},
    "tax": {"type": "number"},
    "total_amount": {"type": "number"},
    "payment_status": {
        "type": "string",
        "enum": ["estimate", "invoiced", "paid", "pending"]
    }
}


POLICE_FIRE_REPORT_SCHEMA: Dict[str, Any] = {
    "document_type": {
        "type": "string",
        "enum": ["police_report", "fire_report"]
    },
    "report_number": {"type": "string"},
    "incident_date": {"type": "string"},
    "incident_time": {"type": "string"},
    "incident_location": {"type": "string"},
    "reporting_officer": {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "badge_number": {"type": "string"},
            "department": {"type": "string"}
        }
    },
    "incident_description": {
        "type": "string",
        "description": "Official narrative of the incident"
    },
    "parties_involved": {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "role": {"type": "string"},
                "contact": {"type": "string"}
            }
        }
    },
    "witness_statements": {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "witness_name": {"type": "string"},
                "statement": {"type": "string"}
            }
        }
    },
    "determination": {
        "type": "string",
        "description": "Arson, accidental, undetermined, etc."
    },
    "follow_up_required": {"type": "boolean"}
}


BUSINESS_INVENTORY_SCHEMA: Dict[str, Any] = {
    "document_type": {
        "type": "string",
        "enum": ["inventory", "financial_record"]
    },
    "business_name": {"type": "string"},
    "record_date": {"type": "string"},
    "inventory_items": {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "item_name": {"type": "string"},
                "category": {"type": "string"},
                "quantity": {"type": "number"},
                "unit_value": {"type": "number"},
                "total_value": {"type": "number"},
                "purchase_date": {"type": "string"},
                "condition": {"type": "string"}
            }
        }
    },
    "total_inventory_value": {"type": "number"},
    "depreciation_schedule": {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "asset": {"type": "string"},
                "original_value": {"type": "number"},
                "current_value": {"type": "number"},
                "depreciation_rate": {"type": "number"}
            }
        }
    }
}


# =============================================================================
# COMBINED SCHEMA FOR DATALAB
# =============================================================================

def get_combined_schema() -> Dict[str, Any]:
    """
    Get combined schema for Datalab marker_extract.
    Datalab will detect document type and extract relevant fields.
    """
    return {
        "document_type": {
            "type": "string",
            "description": "Type of document",
            "enum": [dt.value for dt in DocumentType if dt != DocumentType.UNKNOWN]
        },
        # Include all possible fields from all schemas
        # Datalab will extract what's present
        **{k: v for k, v in FNOL_SCHEMA.items() if k != "document_type"},
        **{k: v for k, v in PROOF_OF_LOSS_SCHEMA.items() if k != "document_type"},
        **{k: v for k, v in COVERAGE_POLICY_SCHEMA.items() if k != "document_type"},
        **{k: v for k, v in CLAIMS_REPORT_SCHEMA.items() if k != "document_type"},
        **{k: v for k, v in DAMAGE_PHOTO_SCHEMA.items() if k != "document_type"},
        **{k: v for k, v in REPAIR_ESTIMATE_SCHEMA.items() if k != "document_type"},
        **{k: v for k, v in POLICE_FIRE_REPORT_SCHEMA.items() if k != "document_type"},
        **{k: v for k, v in BUSINESS_INVENTORY_SCHEMA.items() if k != "document_type"},
    }


def get_schema_for_type(doc_type: DocumentType) -> Dict[str, Any]:
    """Get specific schema for a document type."""
    schemas = {
        DocumentType.FNOL: FNOL_SCHEMA,
        DocumentType.PROOF_OF_LOSS: PROOF_OF_LOSS_SCHEMA,
        DocumentType.COVERAGE_POLICY: COVERAGE_POLICY_SCHEMA,
        DocumentType.CLAIMS_REPORT: CLAIMS_REPORT_SCHEMA,
        DocumentType.DAMAGE_PHOTO: DAMAGE_PHOTO_SCHEMA,
        DocumentType.REPAIR_ESTIMATE: REPAIR_ESTIMATE_SCHEMA,
        DocumentType.POLICE_FIRE_REPORT: POLICE_FIRE_REPORT_SCHEMA,
        DocumentType.BUSINESS_INVENTORY: BUSINESS_INVENTORY_SCHEMA,
    }
    return schemas.get(doc_type, {})
