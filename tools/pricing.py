"""Deterministic pricing tool.

Every number in a proposal comes from here and from RATE_CARD.
The LLM writes proposal language only; it never invents a price.
"""

from data.catalog import RATE_CARD, SERVICES


def build_quote(service_ids: list[str], branches: int) -> dict:
    
    """Return an itemised quote for the requested services and branches."""
    
    if branches <= 0:
        raise ValueError("branches must be a positive number")

    by_id = {service["id"]: service for service in SERVICES}
    unknown = [
        service_id for service_id in service_ids if service_id not in by_id
    ]
    if unknown:
        raise ValueError(f"Unknown service id(s): {', '.join(unknown)}")

    lines = []
    for service_id in service_ids:
        service = by_id[service_id]
        effort = service["effort_person_days_per_branch"] * branches
        lines.append(
            {
                "service_id": service_id,
                "service_name": service["name"],
                "effort_person_days": effort,
                "amount_inr": effort * RATE_CARD["person_day_rate_inr"],
            }
        )

    effort_person_days = sum(
        line["effort_person_days"] for line in lines
    )
    base_amount_inr = sum(line["amount_inr"] for line in lines)
    gst_amount_inr = round(
        base_amount_inr * RATE_CARD["gst_percent"] / 100
    )

    return {
        "branches": branches,
        "lines": lines,
        "effort_person_days": effort_person_days,
        "base_amount_inr": base_amount_inr,
        "gst_percent": RATE_CARD["gst_percent"],
        "gst_amount_inr": gst_amount_inr,
        "total_amount_inr": base_amount_inr + gst_amount_inr,
        "currency": RATE_CARD["currency"],
    }