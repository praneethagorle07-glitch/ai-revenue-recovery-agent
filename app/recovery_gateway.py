from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib

@dataclass
class ActionResult:
    success: bool
    action: str
    message: str
    recovered_amount: float = 0.0

class MockRecoveryGateway:
    """
    Safe demo adapter. It never calls a live payment API.

    The deterministic success rule makes demos repeatable while still
    behaving like an external payment/recovery system.
    """

    def execute(self, row, action: str, recovery_probability: float) -> ActionResult:
        amount = float(row["amount"])
        payment_id = row["payment_id"]

        if action in {"escalate", "stop"}:
            return ActionResult(False, action, f"No automated money action for {action}.")

        raw = f"{payment_id}:{action}:{row['failure_reason']}".encode()
        bucket = int(hashlib.sha256(raw).hexdigest()[:8], 16) % 1000
        threshold = int(min(max(recovery_probability, 0.03), 0.95) * 1000)
        success = bucket < threshold

        if success:
            return ActionResult(
                True, action,
                f"SIMULATED success at {datetime.now(timezone.utc).isoformat()}",
                amount
            )

        return ActionResult(False, action, "SIMULATED intervention did not recover payment.")
