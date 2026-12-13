"""Groq proposal drafting.

Groq rewrites the verified proposal as polished client language.
It receives locked facts only and must not change any service,
effort figure, amount, compliance rule, or reference.
"""

from pydantic import BaseModel, Field

from agents.pricing import PricingResult
from agents.proposal import ProposalResult
from agents.solution import SolutionResult
from llm.provider import ask_groq


class DraftResult(BaseModel):
    rfq_id: str
    client_name: str
    draft_text: str
    effort_person_days: int = Field(gt=0)
    total_amount_inr: int = Field(gt=0)
    status: str


def run_drafting(
    solution: SolutionResult,
    pricing: PricingResult,
    proposal: ProposalResult,
) -> DraftResult:
    """Draft polished proposal language from verified inputs."""
    system_prompt = (
        "You are a professional proposal writer for "
        "VidarbhaTrust Solutions, an IT services company serving "
        "banks and co-operative banks. Write clear, confident, "
        "client-ready English. Use only the facts provided. "
        "Never invent services, clients, certifications, "
        "timelines, or numbers. Write every amount as plain "
        "digits without commas, exactly as provided."
    )

    user_prompt = f"""
Rewrite the verified proposal below as a polished client proposal.

Keep these sections in order:
1. Title
2. Executive summary
3. Understanding of the requirement
4. Proposed solution
5. Commercial summary
6. Compliance
7. Reference proposals
8. Closing

Locked facts that must appear exactly:
- Client: {proposal.client_name}
- RFQ: {proposal.rfq_id}
- Branches: {proposal.branches}
- Total effort: {pricing.effort_person_days} person-days
- Base amount: INR {pricing.base_amount_inr}
- GST {pricing.gst_percent}%: INR {pricing.gst_amount_inr}
- Total with GST: INR {pricing.total_amount_inr}
- Reference proposals: {", ".join(proposal.reference_proposal_ids)}

Verified proposal:
{proposal.proposal_text}
"""

    draft_text = ask_groq(system_prompt, user_prompt)

    plain_text = draft_text.replace(",", "")
    required_values = [
        str(pricing.effort_person_days),
        str(pricing.base_amount_inr),
        str(pricing.gst_amount_inr),
        str(pricing.total_amount_inr),
    ]
    missing = [
        value for value in required_values if value not in plain_text
    ]
    if missing:
        raise ValueError(
            "Draft changed or dropped locked values: "
            f"{', '.join(missing)}"
        )

    return DraftResult(
        rfq_id=proposal.rfq_id,
        client_name=proposal.client_name,
        draft_text=draft_text,
        effort_person_days=pricing.effort_person_days,
        total_amount_inr=pricing.total_amount_inr,
        status="Draft ready for verification and approval",
    )