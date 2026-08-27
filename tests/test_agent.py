import pandas as pd
from app.data_generator import generate
from app.model import train
from app.agent import RevenueRecoveryAgent

def test_agent_process(tmp_path):
    df = generate(30, seed=1)
    train()
    agent = RevenueRecoveryAgent()
    event = agent.process(df.iloc[0].to_dict())

    assert "payment_id" in event
    assert "action" in event
    assert "recovery_probability" in event
