"""Verify the data layer and deterministic pricing calculation."""

from data.catalog import CLIENT_RFQ, PAST_PROPOSALS, RATE_CARD, SERVICES


def main() -> None:
    print(f"Services: {len(SERVICES)}")
    print(f"Past proposals: {len(PAST_PROPOSALS)}")
    print(f"Client RFQ branches: {CLIENT_RFQ['branches']}")

    # Pricing calculation: deterministic business rules only, no LLM.
    effort_person_days = sum(
        service["effort_person_days_per_branch"] * CLIENT_RFQ["branches"]
        for service in SERVICES
        if service["id"] in CLIENT_RFQ["services_requested"]
    )

    base_amount = effort_person_days * RATE_CARD["person_day_rate_inr"]
    gst_amount = base_amount * RATE_CARD["gst_percent"] / 100
    total_amount = base_amount + gst_amount

    print(f"Total effort (person-days): {effort_person_days}")
    print(f"Total with GST (INR): {total_amount:.0f}")


if __name__ == "__main__":
    main()