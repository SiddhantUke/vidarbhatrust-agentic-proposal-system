"""Interactive application.

A new client case enters through raw RFQ text or guided bank
details. Both modes run the complete workflow and produce a
final proposal packet after approval by James.
"""

import uuid

from langgraph.types import Command

from agents.packet import run_packet
from data.catalog import SERVICES
from workflow.graph import build_workflow

CHECKPOINT_PATH = "output/workflow_checkpoints.sqlite"


def read_raw_rfq_text() -> str:
    print("Paste the client RFQ message.")
    print("Type END on a new line when finished.")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def read_guided_rfq() -> dict:
    print("Enter the bank details.")
    rfq_id = input("RFQ id: ").strip()
    client_name = input("Bank name: ").strip()
    need = input("Requirement in one line: ").strip()
    branches = int(input("Number of branches: ").strip())

    print("Available services:")
    for index, service in enumerate(SERVICES, start=1):
        print(f"{index}. {service['name']}")
    choices = input(
        "Choose service numbers separated by commas: "
    ).strip()
    services_requested = [
        SERVICES[int(choice.strip()) - 1]["id"]
        for choice in choices.split(",")
        if choice.strip()
    ]

    reply_within_days = int(
        input("Reply within days: ").strip()
    )
    compliance_text = input(
        "Compliance rules separated by semicolons: "
    ).strip()
    compliance = [
        rule.strip()
        for rule in compliance_text.split(";")
        if rule.strip()
    ]

    return {
        "id": rfq_id,
        "from": client_name,
        "need": need,
        "branches": branches,
        "services_requested": services_requested,
        "reply_within_days": reply_within_days,
        "compliance": compliance,
    }


def main() -> None:
    print("VidarbhaTrust Agentic Proposal System")
    print("1. Paste raw RFQ message")
    print("2. Enter bank details step by step")
    mode = input("Choose 1 or 2: ").strip()

    if mode == "1":
        workflow_input = {"rfq_text": read_raw_rfq_text()}
    elif mode == "2":
        workflow_input = {"rfq": read_guided_rfq()}
    else:
        raise ValueError("Choose 1 or 2")

    graph = build_workflow(checkpoint_path=CHECKPOINT_PATH)
    config = {
        "configurable": {"thread_id": str(uuid.uuid4())}
    }

    paused = graph.invoke(workflow_input, config)
    request = paused["__interrupt__"][0].value

    print()
    print("Proposal ready for approval")
    print(f"RFQ: {request['rfq_id']}")
    print(f"Client: {request['client_name']}")
    print(
        "Effort (person-days): "
        f"{request['effort_person_days']}"
    )
    print(
        "Total with GST (INR): "
        f"{request['total_amount_inr']}"
    )
    print(f"Checks passed: {request['checks_passed']}")
    print(f"Issues found: {request['issues_found']}")
    print()
    print("Decision options: approve / request_changes / reject")
    decision = input("James decision: ").strip().lower()
    note = input("Approval note: ").strip()

    final = graph.invoke(
        Command(
            resume={
                "decision": decision,
                "approver": "James",
                "note": note,
            }
        ),
        config,
    )
    approval = final["approval"]
    print(f"Final status: {approval.final_status}")

    if approval.ready_to_send:
        packet = run_packet(
            final["proposal"],
            final["verification"],
            approval,
            draft_text=final["draft"].draft_text,
        )
        print(f"Final packet: {packet.file_path}")
    else:
        print("Final packet not created.")


if __name__ == "__main__":
    main()