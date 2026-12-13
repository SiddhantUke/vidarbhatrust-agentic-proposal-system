"""Intake Agent.

Reads a client RFQ and converts it into a validated, structured
requirement that every later agent can use safely.
"""

from pydantic import BaseModel, Field

from data.catalog import SERVICES


class IntakeResult(BaseModel):
    rfq_id: str
    client_name: str
    need: str
    branches: int = Field(gt=0)
    services_requested: list[str]
    service_names: list[str]
    reply_within_days: int = Field(gt=0)
    compliance: list[str]
    summary: str


def run_intake(rfq: dict) -> IntakeResult:
    """Validate one client RFQ and return the structured requirement."""
    by_id = {service["id"]: service for service in SERVICES}
    unknown = [
        service_id
        for service_id in rfq["services_requested"]
        if service_id not in by_id
    ]
    if unknown:
        raise ValueError(f"Unknown service id(s): {', '.join(unknown)}")

    service_names = [
        by_id[service_id]["name"]
        for service_id in rfq["services_requested"]
    ]
    summary = (
        f"{rfq['from']} requires {', '.join(service_names)} "
        f"for {rfq['branches']} branches, with a reply "
        f"within {rfq['reply_within_days']} days."
    )

    return IntakeResult(
        rfq_id=rfq["id"],
        client_name=rfq["from"],
        need=rfq["need"],
        branches=rfq["branches"],
        services_requested=rfq["services_requested"],
        service_names=service_names,
        reply_within_days=rfq["reply_within_days"],
        compliance=rfq["compliance"],
        summary=summary,
    )