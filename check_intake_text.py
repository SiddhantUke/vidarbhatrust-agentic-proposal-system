"""Verify Groq intake from a raw client RFQ message."""

from agents.intake_text import run_intake_from_text

RFQ_TEXT = """
Subject: Request for Quotation RFQ-2026-001

Dear VidarbhaTrust Solutions team,

We are a Co-operative Bank with 12 branches. We require loan
document processing automation for KYC and loan documents, along
with a customer support chatbot that answers from our help
articles with citations.

Please submit your proposal within 7 days.

Compliance requirements:
- Data stays within India
- Human review before any customer-facing output

Regards,
Co-operative Bank
"""


def main() -> None:
    intake = run_intake_from_text(RFQ_TEXT)

    print(f"RFQ: {intake.rfq_id}")
    print(f"Client: {intake.client_name}")
    print(f"Branches: {intake.branches}")
    print(f"Services: {', '.join(intake.service_names)}")
    print(f"Reply within days: {intake.reply_within_days}")
    print(f"Compliance rules: {len(intake.compliance)}")
    for rule in intake.compliance:
        print(f"- {rule}")
    print(f"Summary: {intake.summary}")

    assert intake.rfq_id == "RFQ-2026-001"
    assert intake.branches == 12
    assert intake.reply_within_days == 7
    assert len(intake.service_names) == 2



if __name__ == "__main__":
    main()