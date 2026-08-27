# Architecture

## Components

### 1. Detection / scoring
A logistic-regression pipeline estimates the probability that a bounded intervention can recover a failed payment.

### 2. Diagnosis
The failure reason is used as a simple, explainable diagnostic signal.

### 3. Policy engine
`policy.py` converts model output plus payment context into one bounded action:

- retry
- payment_link
- reminder
- escalate
- stop

### 4. Recovery gateway
`MockRecoveryGateway` represents the external payment system. It is deliberately simulated so that the repository can be run without credentials or real transactions.

### 5. Audit trail
Every decision is written to `data/audit_log.jsonl`, including:

- payment ID
- amount
- probability
- failure reason
- action
- reason
- escalation flag
- success
- recovered amount
- timestamp

### 6. Measurement
The dashboard reports intervention count, recovered payments, simulated recovered value and recovery rate.

## Production extension

A production implementation would add:

- Razorpay test-mode API adapter
- verified webhook ingestion
- idempotency keys
- persistent database
- feature store
- model monitoring
- role-based approval for high-value cases
- consent/compliance controls
- human review queues
