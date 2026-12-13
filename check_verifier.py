"""Verify the Verifier against the current client RFQ."""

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

    print(f"RFQ: {verification.rfq_id}")
    print(f"Checks passed: {len(verification.checks)}")
    print(f"Issues found: {len(verification.issues)}")
    for passed_check in verification.checks:
        print(f"- {passed_check}")
    print(f"Status: {verification.status}")

    assert verification.passed is True
    assert verification.issues == []


if __name__ == "__main__":
    main()