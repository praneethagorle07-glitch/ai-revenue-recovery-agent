from pathlib import Path
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .agent import RevenueRecoveryAgent

app = FastAPI(
    title="AI Revenue Recovery Agent",
    description="Safe synthetic demo API for bounded revenue recovery.",
    version="1.0.0"
)

class Payment(BaseModel):
    payment_id: str
    amount: float = Field(gt=0)
    attempts: int = Field(ge=1)
    days_since_last_success: int = Field(ge=0)
    prior_success_rate: float = Field(ge=0, le=1)
    failure_reason: str
    channel: str
    customer_segment: str

@app.get("/health")
def health():
    return {"status": "ok", "mode": "synthetic-demo"}

@app.post("/recover")
def recover(payment: Payment):
    try:
        agent = RevenueRecoveryAgent()
        event = agent.process(payment.model_dump())
        return event
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Model not found. Run: python -m app.data_generator && python -m app.model"
        )
