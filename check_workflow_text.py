"""Verify raw RFQ text through the complete workflow."""

from pathlib import Path

from langgraph.types import Command

from agents.packet import run_packet
from check_intake_text import RFQ_TEXT
from workflow.graph import build_workflow


def main() -> None:
    graph = build_workflow()
    config = {"configurable": {"thread_id": "RFQ-2026-001-TEXT"}}

    paused = graph.invoke({"rfq_text": RFQ_TEXT}, config)
    approval_request = paused["__interrupt__"][0].value

    print("Workflow paused for approval")
    print(f"RFQ: {approval_request['rfq_id']}")
    print(f"Client: {approval_request['client_name']}")
    print(
        "Effort (person-days): "
        f"{approval_request['effort_person_days']}"
    )
    print(
        "Total with GST (INR): "
        f"{approval_request['total_amount_inr']}"
    )
    print(f"Checks passed: {approval_request['checks_passed']}")
    print(f"Issues found: {approval_request['issues_found']}")

    final = graph.invoke(
        Command(
            resume={
                "decision": "approve",
                "approver": "James",
                "note": "Approved for client submission.",
            }
        ),
        config,
    )
    packet = run_packet(
        final["proposal"],
        final["verification"],
        final["approval"],
    )

    print(f"Final status: {final['approval'].final_status}")
    print(f"Final packet: {packet.file_path}")

    packet_text = Path(packet.file_path).read_text(
        encoding="utf-8"
    )
    assert approval_request["effort_person_days"] == 84
    assert approval_request["total_amount_inr"] == 792960
    assert approval_request["checks_passed"] == 17
    assert "Decision: approve" in packet_text


if __name__ == "__main__":
    main()