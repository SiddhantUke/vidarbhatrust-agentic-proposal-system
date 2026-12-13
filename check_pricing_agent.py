"""Verify the Pricing Agent against the current client RFQ."""

from agents.intake import run_intake
from agents.pricing import run_pricing
from agents.retrieval import run_retrieval
from agents.solution import run_solution
from data.catalog import CLIENT_RFQ


def main() -> None:
    intake = run_intake(CLIENT_RFQ)
    matches = run_retrieval(intake)
    solution = run_solution(intake, matches)
    pricing = run_pricing(solution)

    print(f"Client: {pricing.client_name}")
    print(f"Branches: {pricing.branches}")
    for line in pricing.lines:
        print(
            f"{line.service_name}: "
            f"{line.effort_person_days} person-days, "
            f"INR {line.amount_inr}"
        )

    print(f"Effort (person-days): {pricing.effort_person_days}")
    print(f"Base amount (INR): {pricing.base_amount_inr}")
    print(f"GST {pricing.gst_percent}% (INR): {pricing.gst_amount_inr}")
    print(f"Total with GST (INR): {pricing.total_amount_inr}")
    print(f"Summary: {pricing.summary}")

    assert pricing.effort_person_days == 84
    assert pricing.base_amount_inr == 672000
    assert pricing.gst_amount_inr == 120960
    assert pricing.total_amount_inr == 792960
    


if __name__ == "__main__":
    main()