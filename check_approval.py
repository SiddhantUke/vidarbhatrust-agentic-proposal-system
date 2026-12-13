"""Verify the Approval step against the current client RFQ."""

from agents.approval import run_approval
from agents.intake import run_intake
from agents.pricing import run_pricing
from agents.proposal import run_proposal
from agents.retrieval import run_retrieval
from agents.solution import run_solution
from agents.verifier import run_verifier
from data.catalog import CLIENT_RFQ


def main() -> None:
    intake = run_intake(CLIENT_RFQ)
    matches = run_retrieval(intake)
    solution = run_solution(intake, matches)
    pricing = run_pricing(solution)
    proposal = run_proposal(solution, pricing)
    verification = run_verifier(solution, pricing, proposal)
    approval = run_approval(
        proposal,
        verification,
        decision="approve",
        approver="James",
        note="Approved for client submission.",
    )

    print(f"RFQ: {approval.rfq_id}")
    print(f"Client: {approval.client_name}")
    print(f"Approver: {approval.approver}")
    print(f"Decision: {approval.decision}")
    print(f"Note: {approval.note}")
    print(f"Final status: {approval.final_status}")
    print(f"Ready to send: {approval.ready_to_send}")

    assert verification.passed is True
    assert approval.ready_to_send is True
    


if __name__ == "__main__":
    main()