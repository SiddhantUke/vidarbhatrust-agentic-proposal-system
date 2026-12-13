"""Pricing Agent.

Converts the structured solution into a commercial quote by calling
the deterministic pricing tool. Every number comes from the rate
card; the LLM never invents a price.
"""

from pydantic import BaseModel, Field

from agents.solution import SolutionResult
from tools.pricing import build_quote


class PricingLine(BaseModel):
    service_id: str
    service_name: str
    effort_person_days: int = Field(gt=0)
    amount_inr: int = Field(gt=0)


class PricingResult(BaseModel):
    rfq_id: str
    client_name: str
    branches: int = Field(gt=0)
    lines: list[PricingLine]
    effort_person_days: int = Field(gt=0)
    base_amount_inr: int = Field(gt=0)
    gst_percent: int = Field(ge=0)
    gst_amount_inr: int = Field(ge=0)
    total_amount_inr: int = Field(gt=0)
    currency: str
    summary: str


def run_pricing(solution: SolutionResult) -> PricingResult:
    """Price one structured solution using the rate card tool."""
    service_ids = [line.service_id for line in solution.lines]
    quote = build_quote(service_ids, solution.branches)

    if quote["effort_person_days"] != solution.total_effort_person_days:
        raise ValueError(
            "Pricing effort does not match solution effort: "
            f"{quote['effort_person_days']} vs "
            f"{solution.total_effort_person_days}"
        )

    summary = (
        f"Commercial quote for {solution.client_name}: "
        f"{quote['currency']} {quote['total_amount_inr']} including "
        f"{quote['gst_percent']} percent GST, for "
        f"{quote['effort_person_days']} person-days across "
        f"{solution.branches} branches."
    )

    return PricingResult(
        rfq_id=solution.rfq_id,
        client_name=solution.client_name,
        branches=solution.branches,
        lines=[PricingLine(**line) for line in quote["lines"]],
        effort_person_days=quote["effort_person_days"],
        base_amount_inr=quote["base_amount_inr"],
        gst_percent=quote["gst_percent"],
        gst_amount_inr=quote["gst_amount_inr"],
        total_amount_inr=quote["total_amount_inr"],
        currency=quote["currency"],
        summary=summary,
    )