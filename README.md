# AI Revenue Recovery Agent

A student-buildathon project for **Razorpay AI Buildathon — Track 3: AI Revenue Recovery**.

## What it does

The agent closes a bounded revenue-recovery loop:

1. Detects failed/at-risk payments.
2. Scores recovery likelihood using a machine-learning model.
3. Diagnoses the likely failure reason.
4. Selects a safe intervention using explicit business rules.
5. Simulates the recovery action in test/sandbox mode.
6. Stops after configured limits and logs every decision.
7. Measures recovered revenue across a synthetic batch.

The project is intentionally designed to work **without live payment credentials**. It uses synthetic payment data and a mock payment/recovery gateway for the demo. This makes the repository reproducible and safe to run.

## Alignment with Track 3

Razorpay's Track 3 asks builders to detect revenue at risk, determine the right intervention, execute a bounded recovery workflow, and show measured money recovered with compliant escalation, stopping rules and an audit trail.

This implementation demonstrates all of those pieces on synthetic data.

## Architecture

```text
Synthetic Payment Batch
        |
        v
+-----------------------+
| Risk / Recovery Model |
| Logistic Regression   |
+-----------+-----------+
            |
            v
+-----------------------+
| Diagnosis + Policy    |
| Engine                |
+-----------+-----------+
            |
            v
+-----------------------+
| Recovery Agent        |
| - retry               |
| - payment link        |
| - reminder            |
| - escalate            |
| - stop                |
+-----------+-----------+
            |
      +-----+------+
      |            |
      v            v
  Mock Gateway   Audit Log
      |            |
      +-----+------+
            v
      Recovery Metrics
            |
            v
     Streamlit Dashboard
```

## Project structure

```text
ai-revenue-recovery-agent/
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── api.py
│   ├── config.py
│   ├── data_generator.py
│   ├── model.py
│   ├── policy.py
│   ├── recovery_gateway.py
│   └── dashboard.py
├── data/
│   └── payments.csv
├── models/
│   └── recovery_model.joblib
├── tests/
│   ├── test_agent.py
│   └── test_policy.py
├── docs/
│   └── architecture.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Run locally

### 1. Create an environment

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Generate data and train the model

```bash
python -m app.data_generator
python -m app.model
```

### 4. Run the dashboard

```bash
streamlit run app/dashboard.py
```

Open the local URL shown by Streamlit.

### 5. Optional API

```bash
uvicorn app.api:app --reload
```

API docs:
```text
http://127.0.0.1:8000/docs
```

## Demo flow

Use the dashboard to:

- load the synthetic batch;
- view revenue at risk;
- inspect recovery probabilities;
- run the bounded recovery agent;
- see recovered amount;
- inspect actions taken;
- inspect the audit trail;
- see cases that were intentionally stopped/escalated.

## Important demo claim

Do **not** claim that the demo recovered real money.

The dashboard reports **simulated recovered revenue on synthetic transactions**. The recovery gateway is a mock adapter. A future production integration would replace that adapter with Razorpay test-mode APIs and verified webhook events.

## Safety / stopping rules

The policy engine prevents uncontrolled automation:

- never retries an already recovered payment;
- maximum 2 automated attempts per payment;
- no automatic retry for permanently invalid payment details;
- high-value cases above the configured threshold require escalation;
- repeated failures are stopped;
- every action is written to an audit log;
- simulated money movement is never performed against a live account.

## Suggested pitch

1. Problem: failed payments silently create revenue leakage.
2. Detection: model ranks cases by recovery probability and value.
3. Diagnosis: agent classifies likely failure reason.
4. Decision: policy engine selects a bounded action.
5. Execution: mock gateway simulates retry/payment-link/reminder.
6. Measurement: dashboard reports attempted, recovered, recovery rate and recovered value.
7. Trust: stopping rules and audit trail make the agent explainable and bounded.
