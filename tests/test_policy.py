from app.policy import choose_action

def base():
    return {
        "payment_id": "pay_test",
        "amount": 1000,
        "attempts": 1,
        "days_since_last_success": 10,
        "prior_success_rate": 0.8,
        "failure_reason": "network_timeout",
        "channel": "upi",
        "customer_segment": "loyal",
    }

def test_network_timeout_retry():
    d = choose_action(base(), 0.8)
    assert d.action == "retry"

def test_invalid_details_uses_payment_link():
    r = base()
    r["failure_reason"] = "invalid_details"
    d = choose_action(r, 0.9)
    assert d.action == "payment_link"

def test_high_value_escalates():
    r = base()
    r["amount"] = 50000
    d = choose_action(r, 0.9)
    assert d.action == "escalate"

def test_max_attempts_stops():
    r = base()
    r["attempts"] = 2
    d = choose_action(r, 0.9)
    assert d.action == "stop"
