"""Solution Agent.

Maps each requested service to the service catalog and calculates
the delivery effort for the client's branch count. Effort always
comes from the catalog; the LLM never invents a number.
"""

from pydantic import BaseModel, Field

from agents.intake import IntakeResult
from data.catalog import SERVICES


class SolutionLine(BaseModel):
    service_id: str
    service_name: str
    covers: str
    effort_person_days: int = Field(gt=0)


class SolutionResult(BaseModel):
    rfq_id: str
    client_name: str
    branches: int = Field(gt=0)
    lines: list[SolutionLine]
    total_effort_person_days: int = Field(gt=0)
    reference_proposal_ids: list[str]
    compliance: list[str]
    summary: str


def run_solution(
    intake: IntakeResult, matches: list[dict]
) -> SolutionResult:
    """Build the proposed solution for one validated requirement."""
    by_id = {service["id"]: service for service in SERVICES}
    unknown = [
        service_id
        for service_id in intake.services_requested
        if service_id not in by_id
    ]
    if unknown:
        raise ValueError(f"Unknown service id(s): {', '.join(unknown)}")

    lines = []
    for service_id in intake.services_requested:
        service = by_id[service_id]
        lines.append(
            SolutionLine(
                service_id=service_id,
                service_name=service["name"],
                covers=service["covers"],
                effort_person_days=(
                    service["effort_person_days_per_branch"]
                    * intake.branches
                ),
            )
        )

    total_effort = sum(line.effort_person_days for line in lines)
    summary = (
        f"Proposed solution for {intake.client_name}: "
        f"{', '.join(intake.service_names)} across "
        f"{intake.branches} branches, with a total effort of "
        f"{total_effort} person-days."
    )

    return SolutionResult(
        rfq_id=intake.rfq_id,
        client_name=intake.client_name,
        branches=intake.branches,
        lines=lines,
        total_effort_person_days=total_effort,
        reference_proposal_ids=[match["id"] for match in matches],
        compliance=intake.compliance,
        summary=summary,
    )