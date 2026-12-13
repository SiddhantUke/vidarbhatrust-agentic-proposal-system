"""Final proposal packet.

Writes the approved proposal, verification summary, and approval
record into one client-ready file. A packet is created only when
the approval result is ready to send.
"""

from pathlib import Path

from pydantic import BaseModel

from agents.approval import ApprovalResult
from agents.proposal import ProposalResult
from agents.verifier import VerificationResult


class PacketResult(BaseModel):
    rfq_id: str
    file_path: str
    status: str


def run_packet(
    proposal: ProposalResult,
    verification: VerificationResult,
    approval: ApprovalResult,
    output_dir: str = "output",
    draft_text: str = "",
) -> PacketResult:
    
    
    """Write the final proposal packet for an approved proposal."""
    if not verification.passed:
        raise ValueError(
            "Final packet blocked: verification did not pass"
        )
    if not approval.ready_to_send:
        raise ValueError(
            "Final packet blocked: proposal is not approved"
        )
    if proposal.rfq_id != approval.rfq_id:
        raise ValueError(
            "Proposal and approval RFQ ids do not match"
        )

    packet_text = "\n".join(
        [
            draft_text or proposal.proposal_text,
            "",
            "---",
            "",
            "## Verification Summary",
            "",
            f"- Checks passed: {len(verification.checks)}",
            f"- Issues found: {len(verification.issues)}",
            f"- Status: {verification.status}",
            "",
            "## Approval Record",
            "",
            f"- Approver: {approval.approver}",
            f"- Decision: {approval.decision}",
            f"- Note: {approval.note}",
            f"- Final status: {approval.final_status}",
            "",
        ]
    )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    file_path = output_path / f"final_proposal_{proposal.rfq_id}.md"
    file_path.write_text(packet_text, encoding="utf-8")

    return PacketResult(
        rfq_id=proposal.rfq_id,
        file_path=str(file_path),
        status="Final proposal packet ready.",
    )