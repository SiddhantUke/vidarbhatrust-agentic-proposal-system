"""Verify the Proposal Agent against the current client RFQ."""

from agents.intake import run_intake
from agents.pricing import run_pricing
from agents.proposal import run_proposal
from agents.retrieval import run_retrieval
from agents.solution import run_solution
from data.catalog import CLIENT_RFQ


def main() -> None:
    intake = run_intake(CLIENT_RFQ)
    matches = run_retrieval(intake)
    solution = run_solution(intake, matches)
    pricing = run_pricing(solution)
    proposal = run_proposal(solution, pricing)

    print(proposal.proposal_text)
    print(f"Status: {proposal.status}")

    assert proposal.effort_person_days == 84
    assert proposal.total_amount_inr == 792960
    assert "792960" in proposal.proposal_text
    assert proposal.reference_proposal_ids == ["PP-3", "PP-1", "PP-2"]
    assert len(proposal.compliance) == 2


if __name__ == "__main__":
    main()