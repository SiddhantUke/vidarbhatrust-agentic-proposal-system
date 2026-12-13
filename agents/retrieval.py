"""Retrieval Agent.

Finds past proposals that are most relevant to the current client
requirement, so the proposal can reuse proven structure and wording.
"""

from agents.intake import IntakeResult
from data.catalog import PAST_PROPOSALS


def run_retrieval(intake: IntakeResult, limit: int = 3) -> list[dict]:
    """Return past proposals ranked by relevance to this requirement."""
    requested = set(intake.services_requested)
    ranked = []

    for proposal in PAST_PROPOSALS:
        matched_services = sorted(
            requested.intersection(proposal["services"])
        )
        if not matched_services:
            continue

        branch_difference = abs(proposal["branches"] - intake.branches)
        ranked.append(
            {
                "id": proposal["id"],
                "client_type": proposal["client_type"],
                "services": proposal["services"],
                "branches": proposal["branches"],
                "outcome": proposal["outcome"],
                "matched_services": matched_services,
                "branch_difference": branch_difference,
                "reason": (
                    f"Matched {len(matched_services)} requested "
                    f"service(s); branch difference is "
                    f"{branch_difference}."
                ),
            }
        )

    ranked.sort(
        key=lambda item: (
            -len(item["matched_services"]),
            item["branch_difference"],
            item["id"],
        )
    )
    return ranked[:limit]