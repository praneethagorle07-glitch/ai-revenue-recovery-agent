from datetime import datetime, timezone
from pathlib import Path
import json
import pandas as pd

from .model import load
from .policy import choose_action
from .recovery_gateway import MockRecoveryGateway

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "data" / "audit_log.jsonl"

class RevenueRecoveryAgent:
    def __init__(self):
        self.model = load()
        self.gateway = MockRecoveryGateway()

    def process(self, row):
        features = pd.DataFrame([row])
        probability = float(self.model.predict_proba(features)[0, 1])
        decision = choose_action(row, probability)
        result = self.gateway.execute(row, decision.action, probability)

        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payment_id": row["payment_id"],
            "amount": float(row["amount"]),
            "recovery_probability": round(probability, 4),
            "failure_reason": row["failure_reason"],
            "action": decision.action,
            "decision_reason": decision.reason,
            "requires_escalation": decision.requires_escalation,
            "success": result.success,
            "recovered_amount": result.recovered_amount,
            "message": result.message,
        }
        AUDIT.parent.mkdir(exist_ok=True)
        with AUDIT.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
        return event

    def run_batch(self, df):
        return pd.DataFrame([self.process(row) for row in df.to_dict("records")])
