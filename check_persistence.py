"""Verify approval pause survives a workflow restart."""

from langgraph.types import Command

from agents.packet import run_packet
from check_intake_text import RFQ_TEXT
from workflow.graph import build_workflow

CHECKPOINT_PATH = "output/workflow_checkpoints.sqlite"
THREAD_ID = "RFQ-2026-001-PERSISTENT"


def main() -> None:
    config = {"configurable": {"thread_id": THREAD_ID}}

    first_graph = build_workflow(
        checkpoint_path=CHECKPOINT_PATH
    )
    paused = first_graph.invoke(
        {"rfq_text": RFQ_TEXT}, config
    )
    approval_request = paused["__interrupt__"][0].value
    print("First run paused for approval")
    print(f"RFQ: {approval_request['rfq_id']}")
    print(
        "Total with GST (INR): "
        f"{approval_request['total_amount_inr']}"
    )
    print(f"Checkpoint file: {CHECKPOINT_PATH}")

    second_graph = build_workflow(
        checkpoint_path=CHECKPOINT_PATH
    )
    final = second_graph.invoke(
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
        draft_text=final["draft"].draft_text,
    )

    print("Second run resumed from SQLite checkpoint")
    print(f"Final status: {final['approval'].final_status}")
    print(f"Final packet: {packet.file_path}")

    assert approval_request["total_amount_inr"] == 792960
    assert final["approval"].ready_to_send is True


if __name__ == "__main__":
    main()