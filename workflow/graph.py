"""LangGraph workflow.

Connects every agent in the locked architecture order with shared
state. The workflow accepts structured RFQ data or raw RFQ text.
The graph pauses at Approval and resumes only when James provides
a decision.
"""

from typing import TypedDict
import sqlite3
from pathlib import Path
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from agents.approval import ApprovalResult, run_approval
from agents.intake import IntakeResult, run_intake
from agents.intake_text import run_intake_from_text
from agents.pricing import PricingLine, PricingResult, run_pricing
from agents.proposal import ProposalResult, run_proposal
from agents.retrieval import run_retrieval
from agents.solution import SolutionLine, SolutionResult, run_solution
from agents.verifier import VerificationResult, run_verifier



from agents.drafting import DraftResult, run_drafting



class WorkflowState(TypedDict, total=False):
    rfq: dict
    rfq_text: str
    intake: IntakeResult
    matches: list[dict]
    solution: SolutionResult
    pricing: PricingResult
    proposal: ProposalResult
    verification: VerificationResult
    draft: DraftResult
    approval: ApprovalResult


def intake_node(state: WorkflowState) -> dict:
    if state.get("rfq_text"):
        return {
            "intake": run_intake_from_text(state["rfq_text"])
        }
    return {"intake": run_intake(state["rfq"])}


def retrieval_node(state: WorkflowState) -> dict:
    return {"matches": run_retrieval(state["intake"])}


def solution_node(state: WorkflowState) -> dict:
    return {
        "solution": run_solution(state["intake"], state["matches"])
    }


def pricing_node(state: WorkflowState) -> dict:
    return {"pricing": run_pricing(state["solution"])}


def proposal_node(state: WorkflowState) -> dict:
    return {
        "proposal": run_proposal(
            state["solution"], state["pricing"]
        )
    }


def verifier_node(state: WorkflowState) -> dict:
    return {
        "verification": run_verifier(
            state["solution"],
            state["pricing"],
            state["proposal"],
        )
    }

def drafting_node(state: WorkflowState) -> dict:
    return {
        "draft": run_drafting(
            state["solution"],
            state["pricing"],
            state["proposal"],
        )
    }



def approval_node(state: WorkflowState) -> dict:
    proposal = state["proposal"]
    verification = state["verification"]

    decision = interrupt(
        {
            "question": "Approve this proposal for client submission?",
            "rfq_id": proposal.rfq_id,
            "client_name": proposal.client_name,
            "effort_person_days": proposal.effort_person_days,
            "total_amount_inr": proposal.total_amount_inr,
            "currency": proposal.currency,
            "verification_passed": verification.passed,
            "checks_passed": len(verification.checks),
            "issues_found": len(verification.issues),
        }
    )

    approval = run_approval(
        proposal,
        verification,
        decision=decision["decision"],
        approver=decision.get("approver", "James"),
        note=decision.get("note", ""),
    )
    return {"approval": approval}


def build_workflow(checkpoint_path: str | None = None):
    """Build and compile the complete proposal workflow."""
    builder = StateGraph(WorkflowState)

    builder.add_node("intake", intake_node)
    builder.add_node("retrieval", retrieval_node)
    builder.add_node("solution", solution_node)
    builder.add_node("pricing", pricing_node)
    builder.add_node("proposal", proposal_node)
    builder.add_node("verifier", verifier_node)
    builder.add_node("drafting", drafting_node)
    builder.add_node("approval", approval_node)

    builder.add_edge(START, "intake")
    builder.add_edge("intake", "retrieval")
    builder.add_edge("retrieval", "solution")
    builder.add_edge("solution", "pricing")
    builder.add_edge("pricing", "proposal")
    builder.add_edge("proposal", "verifier")
    builder.add_edge("verifier", "drafting")
    builder.add_edge("drafting", "approval")
    builder.add_edge("approval", END)
    

    serializer = JsonPlusSerializer(
        allowed_msgpack_modules=[
            ("agents.intake", "IntakeResult"),
            ("agents.solution", "SolutionLine"),
            ("agents.solution", "SolutionResult"),
            ("agents.pricing", "PricingLine"),
            ("agents.pricing", "PricingResult"),
            ("agents.proposal", "ProposalResult"),
            ("agents.verifier", "VerificationResult"),
            ("agents.drafting", "DraftResult"),
            ("agents.approval", "ApprovalResult"),
        ]
    )
    if checkpoint_path:
        Path(checkpoint_path).parent.mkdir(
            parents=True, exist_ok=True
        )
        connection = sqlite3.connect(
            checkpoint_path, check_same_thread=False
        )
        checkpointer = SqliteSaver(
            connection, serde=serializer
        )
    else:
        checkpointer = InMemorySaver(serde=serializer)

    return builder.compile(checkpointer=checkpointer)


__all__ = ["build_workflow", "Command"]