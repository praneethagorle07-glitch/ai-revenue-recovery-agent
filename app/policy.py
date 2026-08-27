from dataclasses import dataclass
from .config import settings

@dataclass
class Decision:
    action: str
    reason: str
    requires_escalation: bool = False

def choose_action(row, recovery_probability: float) -> Decision:
    amount = float(row["amount"])
    attempts = int(row["attempts"])
    failure = row["failure_reason"]

    if attempts >= settings.max_attempts:
        return Decision("stop", "Maximum automated attempts reached.")

    if failure == "invalid_details":
        return Decision(
            "payment_link",
            "Payment details appear invalid; avoid blind retries and request a corrected payment."
        )

    if failure == "expired_card":
        return Decision(
            "payment_link",
            "Expired payment instrument; request an updated payment method."
        )

    if amount >= settings.high_value_threshold:
        return Decision(
            "escalate",
            "High-value transaction requires human review before further intervention.",
            True
        )

    if recovery_probability < settings.minimum_recovery_probability:
        return Decision(
            "reminder",
            "Recovery probability is below the automatic-action threshold."
        )

    if failure == "network_timeout":
        return Decision("retry", "Transient network failure is suitable for a bounded retry.")

    if failure == "authentication_required":
        return Decision(
            "payment_link",
            "Customer authentication may be required; generate a fresh payment link."
        )

    if failure == "insufficient_funds":
        return Decision(
            "reminder",
            "Insufficient funds; remind customer and provide a safe payment path."
        )

    return Decision("payment_link", "Fallback recovery path with a fresh payment link.")
