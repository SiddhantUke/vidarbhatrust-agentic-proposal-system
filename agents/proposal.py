"""Proposal Agent.

Assembles the client proposal from the structured solution and the
commercial quote. Every service, effort figure, and amount in the
proposal comes from those verified inputs; nothing is invented here.
"""

from pydantic import BaseModel, Field

from agents.pricing import PricingResult
from agents.solution import SolutionResult


class ProposalResult(BaseModel):
    rfq_id: str
    client_name: str
    branches: int = Field(gt=0)
    title: str
    proposal_text: str
    reference_proposal_ids: list[str]
    compliance: list[str]
    effort_person_days: int = Field(gt=0)
    total_amount_inr: int = Field(gt=0)
    currency: str
    status: str


def run_proposal(
    solution: SolutionResult, pricing: PricingResult
) -> ProposalResult:
    """Assemble one client proposal from solution and pricing."""
    if solution.rfq_id != pricing.rfq_id:
        raise ValueError("Solution and pricing RFQ ids do not match")
    if solution.client_name != pricing.client_name:
        raise ValueError("Solution and pricing clients do not match")
    if solution.branches != pricing.branches:
        raise ValueError("Solution and pricing branches do not match")
    if solution.total_effort_person_days != pricing.effort_person_days:
        raise ValueError("Solution and pricing effort do not match")

    title = (
        f"Proposal for {solution.client_name} "
        f"({solution.rfq_id})"
    )

    solution_lines = [
        (
            f"- {line.service_name}: {line.covers}. "
            f"Effort: {line.effort_person_days} person-days."
        )
        for line in solution.lines
    ]
    pricing_lines = [
        (
            f"- {line.service_name}: "
            f"{line.effort_person_days} person-days, "
            f"{pricing.currency} {line.amount_inr}."
        )
        for line in pricing.lines
    ]
    compliance_lines = [
        f"- {rule}" for rule in solution.compliance
    ]

    sections = [
        title,
        "",
        "Executive summary",
        solution.summary,
        "",
        "Proposed solution",
        *solution_lines,
        "",
        "Commercial summary",
        *pricing_lines,
        f"Base amount: {pricing.currency} {pricing.base_amount_inr}.",
        (
            f"GST {pricing.gst_percent}%: "
            f"{pricing.currency} {pricing.gst_amount_inr}."
        ),
        (
            f"Total with GST: {pricing.currency} "
            f"{pricing.total_amount_inr}."
        ),
        "",
        "Compliance",
        *compliance_lines,
        "",
        "Reference proposals",
        ", ".join(solution.reference_proposal_ids),
    ]

    return ProposalResult(
        rfq_id=solution.rfq_id,
        client_name=solution.client_name,
        branches=solution.branches,
        title=title,
        proposal_text="\n".join(sections),
        reference_proposal_ids=solution.reference_proposal_ids,
        compliance=solution.compliance,
        effort_person_days=pricing.effort_person_days,
        total_amount_inr=pricing.total_amount_inr,
        currency=pricing.currency,
        status="Ready for review and approval",
    )