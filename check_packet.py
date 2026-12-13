"""Verify the final proposal packet through the full workflow."""

from pathlib import Path

from langgraph.types import Command

from agents.packet import run_packet
from data.catalog import CLIENT_RFQ
from workflow.graph import build_workflow


def main() -> None:
    graph = build_workflow()
    config = {"configurable": {"thread_id": CLIENT_RFQ["id"]}}

    graph.invoke({"rfq": CLIENT_RFQ}, config)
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

    print(f"RFQ: {packet.rfq_id}")
    print(f"Final packet: {packet.file_path}")
    print(f"Status: {packet.status}")

    packet_text = Path(packet.file_path).read_text(
        encoding="utf-8"
    )
    assert "792960" in packet_text
    assert "Checks passed: 17" in packet_text
    assert "Decision: approve" in packet_text


if __name__ == "__main__":
    main()