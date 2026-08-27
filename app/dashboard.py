from pathlib import Path
import pandas as pd
import streamlit as st

from .agent import RevenueRecoveryAgent

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "payments.csv"

st.set_page_config(page_title="AI Revenue Recovery Agent", page_icon="💸", layout="wide")

st.title("💸 AI Revenue Recovery Agent")
st.caption("Razorpay AI Buildathon — Track 3 | Synthetic demo")

if not DATA.exists():
    st.error("payments.csv not found. Run `python -m app.data_generator` first.")
    st.stop()

df = pd.read_csv(DATA)

st.sidebar.header("Controls")
sample_size = st.sidebar.slider("Batch size", 25, min(500, len(df)), 150)
run = st.sidebar.button("Run Recovery Agent", type="primary")

sample = df.sample(sample_size, random_state=7).copy()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Batch value", f"₹{sample.amount.sum():,.0f}")
col2.metric("At-risk payments", f"{len(sample):,}")
col3.metric("Avg. prior success", f"{sample.prior_success_rate.mean()*100:.1f}%")
col4.metric("Failed attempts", f"{(sample.attempts > 1).sum():,}")

st.subheader("At-risk payment batch")
st.dataframe(sample.head(100), use_container_width=True, hide_index=True)

if run:
    with st.spinner("Running bounded recovery workflow..."):
        agent = RevenueRecoveryAgent()
        results = agent.run_batch(sample)

    st.success("Recovery workflow completed in synthetic demo mode.")

    attempted = int((~results.action.isin(["stop", "escalate"])).sum())
    recovered = int(results.success.sum())
    recovered_value = float(results.recovered_amount.sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Automated interventions", attempted)
    c2.metric("Recovered payments", recovered)
    c3.metric("Simulated money recovered", f"₹{recovered_value:,.0f}")
    c4.metric("Recovery rate", f"{(recovered/attempted*100 if attempted else 0):.1f}%")

    st.subheader("Agent decisions")
    st.dataframe(
        results[[
            "payment_id", "amount", "recovery_probability",
            "failure_reason", "action", "decision_reason",
            "success", "recovered_amount"
        ]],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Action distribution")
    st.bar_chart(results["action"].value_counts())

    st.subheader("Audit trail")
    st.dataframe(results, use_container_width=True, hide_index=True)

st.info(
    "Demo safety: all transactions are synthetic and the gateway is a mock adapter. "
    "No real payment is created, retried, charged, or refunded."
)
