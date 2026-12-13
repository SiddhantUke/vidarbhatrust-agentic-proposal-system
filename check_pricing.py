"""Verify the pricing tool against the Step 2 numbers."""

from tools.pricing import build_quote


def main() -> None:
    quote = build_quote(["doc-automation", "ai-chatbot"], 12)

    for line in quote["lines"]:
        print(
            f"{line['service_name']}: "
            f"{line['effort_person_days']} person-days, "
            f"INR {line['amount_inr']}"
        )

    print(f"Effort (person-days): {quote['effort_person_days']}")
    print(f"Base amount (INR): {quote['base_amount_inr']}")
    print(f"GST {quote['gst_percent']}% (INR): {quote['gst_amount_inr']}")
    print(f"Total with GST (INR): {quote['total_amount_inr']}")

    assert quote["effort_person_days"] == 84
    assert quote["total_amount_inr"] == 792960


if __name__ == "__main__":
    main()