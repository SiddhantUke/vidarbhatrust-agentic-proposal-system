"""Verify the Intake Agent against the current client RFQ."""

from agents.intake import run_intake
from data.catalog import CLIENT_RFQ


def main() -> None:
    result = run_intake(CLIENT_RFQ)

    print(f"RFQ: {result.rfq_id}")
    print(f"Client: {result.client_name}")
    print(f"Branches: {result.branches}")
    print(f"Services: {', '.join(result.service_names)}")
    print(f"Reply within days: {result.reply_within_days}")
    print(f"Compliance rules: {len(result.compliance)}")
    print(f"Summary: {result.summary}")

    assert result.branches == 12
    assert result.services_requested == ["doc-automation", "ai-chatbot"]
    assert len(result.compliance) == 2


if __name__ == "__main__":
    main()