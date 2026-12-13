"""Verify the Retrieval Agent against the current client RFQ."""

from agents.intake import run_intake
from agents.retrieval import run_retrieval
from data.catalog import CLIENT_RFQ


def main() -> None:
    intake = run_intake(CLIENT_RFQ)
    matches = run_retrieval(intake)

    print(f"Requirement: {intake.summary}")
    for rank, match in enumerate(matches, start=1):
        print(
            f"{rank}. {match['id']} | {match['client_type']} | "
            f"{match['branches']} branches | {match['outcome']}"
        )
        print(f"   Reason: {match['reason']}")

    assert [match["id"] for match in matches] == ["PP-3", "PP-1", "PP-2"]



if __name__ == "__main__":
    main()