"""Quality checks for the VidarbhaTrust proposal system."""

import pytest

from agents.approval import run_approval
from agents.intake import run_intake
from agents.packet import run_packet
from agents.pricing import run_pricing
from agents.proposal import run_proposal
from agents.retrieval import run_retrieval
from agents.solution import run_solution
from agents.verifier import run_verifier
from data.catalog import CLIENT_RFQ
from tools.pricing import build_quote


def build_chain():
    intake = run_intake(CLIENT_RFQ)
    matches = run_retrieval(intake)
    solution = run_solution(intake, matches)
    pricing = run_pricing(solution)
    proposal = run_proposal(solution, pricing)
    verification = run_verifier(solution, pricing, proposal)
    return solution, pricing, proposal, verification


def test_pricing_mathematics():
    quote = build_quote(
        ["doc-automation", "ai-chatbot"], branches=12
    )
    assert quote["effort_person_days"] == 84
    assert quote["base_amount_inr"] == 672000
    assert quote["gst_amount_inr"] == 120960
    assert quote["total_amount_inr"] == 792960


def test_pricing_rejects_unknown_service():
    with pytest.raises(ValueError):
        build_quote(["unknown-service"], branches=12)


def test_pricing_rejects_zero_branches():
    with pytest.raises(ValueError):
        build_quote(["doc-automation"], branches=0)


def test_retrieval_ranking():
    intake = run_intake(CLIENT_RFQ)
    matches = run_retrieval(intake)
    assert [match["id"] for match in matches] == [
        "PP-3",
        "PP-1",
        "PP-2",
    ]


def test_solution_effort():
    solution, _, _, _ = build_chain()
    assert solution.total_effort_person_days == 84
    assert solution.reference_proposal_ids == [
        "PP-3",
        "PP-1",
        "PP-2",
    ]


def test_verification_passes():
    _, _, _, verification = build_chain()
    assert verification.passed is True
    assert len(verification.checks) == 17
    assert verification.issues == []


def test_approval_ready_to_send():
    _, _, proposal, verification = build_chain()
    approval = run_approval(
        proposal, verification, decision="approve"
    )
    assert approval.ready_to_send is True


def test_rejection_blocks_packet(tmp_path):
    _, _, proposal, verification = build_chain()
    approval = run_approval(
        proposal, verification, decision="reject"
    )
    assert approval.ready_to_send is False
    with pytest.raises(ValueError):
        run_packet(
            proposal,
            verification,
            approval,
            output_dir=str(tmp_path),
        )


def test_approved_packet_written(tmp_path):
    _, _, proposal, verification = build_chain()
    approval = run_approval(
        proposal, verification, decision="approve"
    )
    packet = run_packet(
        proposal,
        verification,
        approval,
        output_dir=str(tmp_path),
    )
    packet_text = open(
        packet.file_path, encoding="utf-8"
    ).read()
    assert "792960" in packet_text
    assert "Checks passed: 17" in packet_text
    assert "Decision: approve" in packet_text