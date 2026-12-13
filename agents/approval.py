"""Approval step.

Records the human decision on a verified proposal. Approval is
possible only when verification passed. Nothing is sent to the
client from here; this step only marks the final status.
"""

from pydantic import BaseModel

from agents.proposal import ProposalResult
from agents.verifier import VerificationResult

VALID_DECISIONS = {"approve", "request_changes", "reject"}


class ApprovalResult(BaseModel):
    rfq_id: str
    client_name: str
    approver: str
    decision: str
    note: str
    final_status: str
    ready_to_send: bool


def run_approval(
    proposal: ProposalResult,
    verification: VerificationResult,
    decision: str,
    approver: str = "James",
    note: str = "",
) -> ApprovalResult:
    """Record the human decision on one verified proposal."""
    decision = decision.strip().lower()
    if decision not in VALID_DECISIONS:
        raise ValueError(
            "Decision must be approve, request_changes, or reject"
        )

    if proposal.rfq_id != verification.rfq_id:
        raise ValueError(
            "Proposal and verification RFQ ids do not match"
        )

    if not verification.passed:
        return ApprovalResult(
            rfq_id=proposal.rfq_id,
            client_name=proposal.client_name,
            approver=approver,
            decision=decision,
            note=note,
            final_status=(
                "Blocked. Verification failed; "
                "correction required before approval."
            ),
            ready_to_send=False,
        )

    if decision == "approve":
        final_status = "Approved by James. Final proposal ready to send."
        ready_to_send = True
    elif decision == "request_changes":
        final_status = "Changes requested by James. Revise and re-verify."
        ready_to_send = False
    else:
        final_status = "Rejected by James. Proposal will not be sent."
        ready_to_send = False

    return ApprovalResult(
        rfq_id=proposal.rfq_id,
        client_name=proposal.client_name,
        approver=approver,
        decision=decision,
        note=note,
        final_status=final_status,
        ready_to_send=ready_to_send,
    )