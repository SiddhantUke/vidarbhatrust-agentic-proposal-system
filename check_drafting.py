"""Verify Groq proposal drafting against the current client RFQ."""

from agents.drafting import run_drafting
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
    draft = run_drafting(solution, pricing, proposal)

    print(draft.draft_text)
    print(f"Status: {draft.status}")

    assert draft.effort_person_days == 84
    assert draft.total_amount_inr == 792960


if __name__ == "__main__":
    main()