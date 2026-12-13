"""Groq intake from raw RFQ text.

Groq reads the client's raw RFQ message and extracts structured
fields. The existing Intake validation then checks every field
against the service catalog before the workflow continues.
"""

import json

from agents.intake import IntakeResult, run_intake
from data.catalog import SERVICES
from llm.provider import ask_groq


def run_intake_from_text(rfq_text: str) -> IntakeResult:
    """Extract structured RFQ fields from raw text with Groq."""
    if not rfq_text.strip():
        raise ValueError("RFQ text is empty")

    service_lines = "\n".join(
        f"- {service['id']}: {service['name']}"
        for service in SERVICES
    )

    system_prompt = (
        "You extract structured fields from a client RFQ message "
        "for VidarbhaTrust Solutions. Return only valid JSON, "
        "with no markdown and no explanation. Use exactly these "
        "keys: id, client_name, need, branches, "
        "services_requested, reply_within_days, compliance. "
        "services_requested must contain only service ids from "
        "the catalog given by the user. branches and "
        "reply_within_days must be integers. compliance must be "
        "a list of short rule strings copied from the message. "
        "Do not invent services, branches, dates, or rules that "
        "are not present in the message."
    )
    user_prompt = (
        "Service catalog:\n"
        f"{service_lines}\n\n"
        "Client RFQ message:\n"
        f"{rfq_text}\n\n"
        "Return the JSON object now."
    )

    reply = ask_groq(system_prompt, user_prompt)

    try:
        extracted = json.loads(reply)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Groq reply was not valid JSON"
        ) from error

    rfq = {
        "id": extracted["id"],
        "from": extracted["client_name"],
        "need": extracted["need"],
        "branches": extracted["branches"],
        "services_requested": extracted["services_requested"],
        "reply_within_days": extracted["reply_within_days"],
        "compliance": extracted["compliance"],
    }
    return run_intake(rfq)