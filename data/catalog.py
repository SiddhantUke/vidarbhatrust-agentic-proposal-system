"""VidarbhaTrust Solutions data layer.

This file contains the service catalog, rate card, past proposals,
and the current client RFQ. Update these values with James's current
business data when available. Pricing must always come from
RATE_CARD; the LLM must never invent numbers.
"""

SERVICES = [
    {
        "id": "doc-automation",
        "name": "Document Processing Automation",
        "covers": (
            "KYC and loan document extraction, validation, "
            "and summary drafting"
        ),
        "effort_person_days_per_branch": 4,
    },
    {
        "id": "ai-chatbot",
        "name": "AI Chatbot for Bank Customer Support",
        "covers": (
            "Customer support chatbot answering from bank help "
            "articles with citations"
        ),
        "effort_person_days_per_branch": 3,
    },
    {
        "id": "support-amc",
        "name": "Software Support and Maintenance (AMC)",
        "covers": (
            "Annual maintenance, SLA support tiers, "
            "and minor enhancements"
        ),
        "effort_person_days_per_branch": 1,
    },
]

RATE_CARD = {
    "person_day_rate_inr": 8000,
    "gst_percent": 18,
    "currency": "INR",
}

PAST_PROPOSALS = [
    {
        "id": "PP-1",
        "client_type": "Co-operative bank",
        "services": ["doc-automation"],
        "branches": 8,
        "outcome": "Won",
    },
    {
        "id": "PP-2",
        "client_type": "Co-operative bank",
        "services": ["ai-chatbot"],
        "branches": 5,
        "outcome": "Won",
    },
    {
        "id": "PP-3",
        "client_type": "Co-operative bank",
        "services": ["doc-automation", "support-amc"],
        "branches": 10,
        "outcome": "Won",
    },
]

CLIENT_RFQ = {
    "id": "RFQ-2026-001",
    "from": "Co-operative Bank",
    "need": (
        "Loan document processing automation for 12 branches "
        "plus a customer support chatbot"
    ),
    "branches": 12,
    "services_requested": ["doc-automation", "ai-chatbot"],
    "reply_within_days": 7,
    "compliance": [
        "Data stays within India",
        "Human review before any customer-facing output",
    ],
}