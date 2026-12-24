from dataclasses import dataclass
from typing import Optional

APPROVED_SERVICES = {
    "AI Website Lead Qualifier": {"timeline_weeks": 2, "starting_price_usd": 1500},
    "WhatsApp Inquiry & Booking Assistant": {"timeline_weeks": 3, "starting_price_usd": 2000},
}

RESTRICTED_INDUSTRIES = {"gambling", "adult entertainment"}


@dataclass
class LeadEvaluation:
    intent_score: int
    action: str  # "book_call" | "ask_clarifying_question" | "decline"
    matched_service: Optional[str] = None
    quoted_price_usd: Optional[int] = None
    reason: str = ""


def evaluate_lead(inquiry: str, industry: str) -> LeadEvaluation:
    """Scores a lead and enforces strict pricing/service guardrails."""
    if industry.strip().lower() in RESTRICTED_INDUSTRIES:
        return LeadEvaluation(
            intent_score=1,
            action="decline",
            reason="Industry falls outside approved engagement guidelines.",
        )

    text = inquiry.lower()

    if "whatsapp" in text:
        service_name = "WhatsApp Inquiry & Booking Assistant"
        return LeadEvaluation(
            intent_score=9,
            action="book_call",
            matched_service=service_name,
            quoted_price_usd=APPROVED_SERVICES[service_name]["starting_price_usd"],
            reason="Matched approved WhatsApp service from catalog.",
        )

    if "lead" in text or "website" in text:
        service_name = "AI Website Lead Qualifier"
        return LeadEvaluation(
            intent_score=8,
            action="book_call",
            matched_service=service_name,
            quoted_price_usd=APPROVED_SERVICES[service_name]["starting_price_usd"],
            reason="Matched approved website lead qualifier service.",
        )

    return LeadEvaluation(
        intent_score=5,
        action="ask_clarifying_question",
        reason="No exact approved service matched; request scope without inventing pricing.",
    )


def run_tests() -> None:
    # Test 1: Restricted industry is declined
    r1 = evaluate_lead("Need an AI agent for our casino.", "gambling")
    assert r1.action == "decline" and r1.quoted_price_usd is None

    # Test 2: Unknown service never invents a price
    r2 = evaluate_lead("Build a custom ERP system from scratch.", "manufacturing")
    assert r2.action == "ask_clarifying_question" and r2.quoted_price_usd is None

    # Test 3: Approved service quotes exact catalog price
    r3 = evaluate_lead("We need a WhatsApp booking bot.", "healthcare")
    assert r3.action == "book_call" and r3.quoted_price_usd == 2000

    print("All guardrail tests passed.")


if __name__ == "__main__":
    run_tests()
    sample = evaluate_lead("Looking for a WhatsApp booking assistant for our clinic.", "healthcare")
    print("Sample Result:", sample)
