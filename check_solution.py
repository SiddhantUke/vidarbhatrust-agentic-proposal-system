"""Verify the Solution Agent against the current client RFQ."""

from agents.intake import run_intake
from agents.retrieval import run_retrieval
from agents.solution import run_solution
from data.catalog import CLIENT_RFQ


def main() -> None:
    intake = run_intake(CLIENT_RFQ)
    matches = run_retrieval(intake)
    solution = run_solution(intake, matches)

    print(f"Client: {solution.client_name}")
    print(f"Branches: {solution.branches}")
    for line in solution.lines:
        print(
            f"{line.service_name}: "
            f"{line.effort_person_days} person-days"
        )
        print(f"   Covers: {line.covers}")

    print(
        "Total effort (person-days): "
        f"{solution.total_effort_person_days}"
    )
    print(
        "Reference proposals: "
        f"{', '.join(solution.reference_proposal_ids)}"
    )
    print(f"Compliance rules: {len(solution.compliance)}")
    print(f"Summary: {solution.summary}")

    assert [line.effort_person_days for line in solution.lines] == [48, 36]
    assert solution.total_effort_person_days == 84
    assert solution.reference_proposal_ids == ["PP-3", "PP-1", "PP-2"]


if __name__ == "__main__":
    main()