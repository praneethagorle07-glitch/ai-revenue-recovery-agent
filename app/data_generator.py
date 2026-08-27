from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "payments.csv"

def generate(n=1200, seed=42):
    rng = np.random.default_rng(seed)

    reasons = [
        "insufficient_funds",
        "network_timeout",
        "bank_decline",
        "expired_card",
        "invalid_details",
        "authentication_required",
        "unknown"
    ]
    channels = ["upi", "card", "netbanking", "wallet"]
    customer_segments = ["new", "returning", "loyal"]

    amount = np.round(rng.lognormal(mean=7.0, sigma=0.75, size=n), 2)
    amount = np.clip(amount, 250, 100000)
    attempts = rng.integers(1, 4, size=n)
    days_since_last_success = rng.integers(1, 180, size=n)
    prior_success_rate = np.round(rng.beta(7, 2, size=n), 3)
    reason = rng.choice(reasons, size=n, p=[.22,.18,.20,.10,.08,.12,.10])
    channel = rng.choice(channels, size=n, p=[.45,.32,.15,.08])
    segment = rng.choice(customer_segments, size=n, p=[.25,.45,.30])

    # Synthetic probability for whether a bounded recovery would succeed.
    reason_bonus = {
        "network_timeout": .24,
        "insufficient_funds": .08,
        "authentication_required": .10,
        "bank_decline": -.02,
        "expired_card": -.18,
        "invalid_details": -.30,
        "unknown": 0.0,
    }
    channel_bonus = {"upi": .08, "card": .03, "netbanking": .01, "wallet": .04}
    segment_bonus = {"new": -.04, "returning": .04, "loyal": .10}

    logits = (
        -0.75
        + 2.0 * (prior_success_rate - .5)
        - 0.28 * (attempts - 1)
        - 0.002 * np.maximum(days_since_last_success - 30, 0)
        + np.array([reason_bonus[x] for x in reason])
        + np.array([channel_bonus[x] for x in channel])
        + np.array([segment_bonus[x] for x in segment])
        + rng.normal(0, .45, n)
    )
    probability = 1 / (1 + np.exp(-logits))
    recovered = rng.binomial(1, np.clip(probability, .03, .93))

    df = pd.DataFrame({
        "payment_id": [f"pay_{i:05d}" for i in range(1, n + 1)],
        "amount": amount,
        "attempts": attempts,
        "days_since_last_success": days_since_last_success,
        "prior_success_rate": prior_success_rate,
        "failure_reason": reason,
        "channel": channel,
        "customer_segment": segment,
        "recovered": recovered
    })

    OUT.parent.mkdir(exist_ok=True)
    df.to_csv(OUT, index=False)
    return df

if __name__ == "__main__":
    df = generate()
    print(f"Generated {len(df)} rows at {OUT}")
