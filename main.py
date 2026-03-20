"""
Claims Agent v2 - Main Entry Point

US Commercial Property Insurance Claims Processing
Using Datalab + LangGraph
"""

import asyncio
import logging
import os
from pathlib import Path

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

from src.application.claims_graph import ClaimsAgent
from src.core.entities import ClaimMetadata


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def main():
    """Main entry point demonstrating claims agent usage."""
    
    print("=" * 60)
    print("Claims Agent v2 - US Commercial Property Insurance")
    print("Powered by Datalab + LangGraph")
    print("=" * 60)
    
    # Check environment
    required_vars = [
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
    ]
    
    missing = [v for v in required_vars if not os.getenv(v)]
    if missing:
        print("\n⚠️  Missing environment variables:")
        for var in missing:
            print(f"   - {var}")
        print("\nSet these variables to enable full functionality.")
        print("Running in placeholder mode...\n")
    
    # Create agent
    agent = ClaimsAgent()
    
    # Sample claim data
    claim_number = "CPP-2024-001234"
    
    # Check for sample documents
    sample_dir = Path(__file__).parent / "sample_documents"
    
    if not sample_dir.exists():
        print(f"\n📁 Creating sample documents directory: {sample_dir}")
        sample_dir.mkdir(exist_ok=True)
        
        # Create sample FNOL
        fnol_file = sample_dir / "fnol_report.txt"
        fnol_file.write_text("""
FIRST NOTICE OF LOSS

Policy Number: CPP-2024-12345
Insured Name: ABC Manufacturing Inc.
Contact: (555) 123-4567, claims@abcmfg.com

Date of Loss: January 15, 2024
Time of Loss: 2:30 AM
Location: 1234 Industrial Blvd, Suite 100, Houston, TX 77001

LOSS DESCRIPTION:
A burst pipe in the main warehouse caused significant water damage to the southern 
section of the building. The incident was discovered by the night security guard 
at approximately 2:30 AM. Emergency services were not called, but a plumber was 
contacted immediately.

Cause of Loss: Water Damage - Burst Pipe
Estimated Damage: $150,000

Reported By: John Smith, Facilities Manager
Report Date: January 15, 2024

Supporting documentation to follow:
- Photos of damage
- Plumber's assessment
- Inventory of damaged equipment
""")
        print(f"   Created: {fnol_file.name}")
        
        # Create sample Proof of Loss
        pol_file = sample_dir / "proof_of_loss.txt"
        pol_file.write_text("""
SWORN STATEMENT IN PROOF OF LOSS

Claim Number: CPP-2024-001234
Policy Number: CPP-2024-12345

I, John Smith, being duly sworn, state:

DATE OF LOSS: January 15, 2024
CAUSE OF LOSS: Water damage from burst pipe

BUILDING DAMAGE:
- Flooring (southern warehouse section): $45,000
- Drywall and painting: $25,000
- Electrical repairs: $15,000
Building Total: $85,000

CONTENTS DAMAGE:
- Manufacturing equipment (3 CNC machines): $35,000
- Raw materials inventory: $20,000
- Finished goods inventory: $10,000
Contents Total: $65,000

TOTAL CLAIMED AMOUNT: $150,000

I declare under penalty of perjury that the foregoing is true and correct.

Signature: John Smith
Date: January 20, 2024

Notarized by: Sarah Johnson, Notary Public
Commission Expires: December 2025
""")
        print(f"   Created: {pol_file.name}")
        
        # Create sample repair estimate
        estimate_file = sample_dir / "repair_estimate.txt"
        estimate_file.write_text("""
REPAIR ESTIMATE

From: BuildRight Contractors LLC
License #: TX-CON-123456
Phone: (555) 987-6543

To: ABC Manufacturing Inc.
Property: 1234 Industrial Blvd, Houston, TX

Date: January 18, 2024

SCOPE OF WORK: Water damage restoration and repairs

LINE ITEMS:
1. Water extraction and drying    Labor    $8,500
2. Flooring removal               Labor    $3,500
3. New flooring materials         Material $28,000
4. Flooring installation          Labor    $13,000
5. Drywall replacement           Material  $8,000
6. Drywall installation          Labor    $12,000
7. Painting                      Labor     $5,000

Subtotal: $78,000
Tax (8.25%): $6,435
TOTAL: $84,435

Estimate valid for 30 days.
""")
        print(f"   Created: {estimate_file.name}")
        
        print("\n✅ Sample documents created. Run again to process them.\n")
        return
    
    # Get document paths
    document_paths = [str(p) for p in sample_dir.glob("*.txt")]
    
    if not document_paths:
        print("❌ No documents found in sample_documents directory.")
        return
    
    print(f"\n📄 Found {len(document_paths)} documents:")
    for path in document_paths:
        print(f"   - {Path(path).name}")
    
    # Create claim metadata (optional - for full mode)
    claim_metadata = ClaimMetadata(
        claim_number=claim_number,
        policy_number="CPP-2024-12345",
        insured_name="ABC Manufacturing Inc.",
        date_of_loss="2024-01-15",
        cause_of_loss="Water Damage - Burst Pipe",
        claim_status="open",
        reserve_amount=150000.0
    )
    
    print(f"\n🔄 Processing claim: {claim_number}")
    print("-" * 40)
    
    # Process claim
    result = await agent.process_claim(
        claim_number=claim_number,
        document_paths=document_paths,
        claim_metadata=claim_metadata
    )
    
    # Display results
    print("\n" + "=" * 60)
    print("📊 PROCESSING RESULTS")
    print("=" * 60)
    
    print(f"\n✅ Claim: {result.claim_number}")
    print(f"📄 Documents Processed: {len(result.extracted_documents)}")
    print(f"📝 Summaries Generated: {len(result.document_summaries)}")
    print(f"🏁 Complete: {result.processing_complete}")
    
    if result.errors:
        print(f"\n⚠️ Errors:")
        for error in result.errors:
            print(f"   - {error}")
    
    # Show document summaries
    print("\n" + "-" * 40)
    print("📝 DOCUMENT SUMMARIES (Strict Mode)")
    print("-" * 40)
    
    for summary in result.document_summaries:
        print(f"\n📄 {summary.document_name}")
        print(f"   Type: {summary.document_type.value}")
        print(f"   Summary: {summary.summary[:200]}...")
        if summary.key_points:
            print("   Key Points:")
            for point in summary.key_points[:3]:
                print(f"      • {point}")
    
    # Show claim notes
    if result.claim_notes:
        print("\n" + "-" * 40)
        print("📋 CLAIM NOTES (Full Mode)")
        print("-" * 40)
        print(result.claim_notes.document_summary[:1000])
        
        if result.claim_notes.key_findings:
            print("\n🔍 Key Findings:")
            for finding in result.claim_notes.key_findings[:5]:
                print(f"   • {finding}")
    
    print("\n" + "=" * 60)
    print("Processing complete!")


if __name__ == "__main__":
    asyncio.run(main())
