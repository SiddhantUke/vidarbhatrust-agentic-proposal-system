"""Verifier.

Checks the assembled proposal against the structured solution and
commercial quote. The proposal moves forward only when every check
passes; otherwise the issues are returned for correction.
"""

from pydantic import BaseModel

from agents.pricing import PricingResult
from agents.proposal import ProposalResult
from agents.solution import SolutionResult


class VerificationResult(BaseModel):
    rfq_id: str
    passed: bool
    checks: list[str]
    issues: list[str]
    status: str


def run_verifier(
    solution: SolutionResult,
    pricing: PricingResult,
    proposal: ProposalResult,
) -> VerificationResult:
    """Verify one assembled proposal against its verified inputs."""
    checks: list[str] = []
    issues: list[str] = []

    def check(condition: bool, passed_message: str, issue: str) -> None:
        if condition:
            checks.append(passed_message)
        else:
            issues.append(issue)

    text = proposal.proposal_text

    check(
        proposal.rfq_id == solution.rfq_id == pricing.rfq_id,
        "RFQ id matches across solution, pricing, and proposal",
        "RFQ id mismatch across solution, pricing, and proposal",
    )
    check(
        proposal.client_name == solution.client_name,
        "Client name matches the solution",
        "Client name does not match the solution",
    )
    check(
        proposal.branches == solution.branches == pricing.branches,
        "Branch count matches across all stages",
        "Branch count mismatch across stages",
    )
    check(
        proposal.effort_person_days
        == solution.total_effort_person_days
        == pricing.effort_person_days,
        "Effort matches across solution, pricing, and proposal",
        "Effort mismatch across solution, pricing, and proposal",
    )
    check(
        proposal.total_amount_inr == pricing.total_amount_inr,
        "Total amount matches the commercial quote",
        "Total amount does not match the commercial quote",
    )
    check(
        str(pricing.base_amount_inr) in text,
        "Base amount is present in the proposal",
        "Base amount is missing from the proposal",
    )
    check(
        str(pricing.gst_amount_inr) in text,
        "GST amount is present in the proposal",
        "GST amount is missing from the proposal",
    )
    check(
        str(pricing.total_amount_inr) in text,
        "Total amount is present in the proposal",
        "Total amount is missing from the proposal",
    )

    for line in solution.lines:
        check(
            line.service_name in text,
            f"Service present: {line.service_name}",
            f"Service missing from proposal: {line.service_name}",
        )
        check(
            str(line.effort_person_days) in text,
            f"Effort present for {line.service_name}",
            f"Effort missing for {line.service_name}",
        )

    for rule in solution.compliance:
        check(
            rule in text,
            f"Compliance rule present: {rule}",
            f"Compliance rule missing: {rule}",
        )

    for reference_id in solution.reference_proposal_ids:
        check(
            reference_id in text,
            f"Reference proposal present: {reference_id}",
            f"Reference proposal missing: {reference_id}",
        )

    passed = not issues
    return VerificationResult(
        rfq_id=proposal.rfq_id,
        passed=passed,
        checks=checks,
        issues=issues,
        status=(
            "Verified. Ready for approval by James."
            if passed
            else "Blocked. Correction required before approval."
        ),
    )