from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    max_attempts: int = 2
    high_value_threshold: float = 25000.0
    minimum_recovery_probability: float = 0.45
    discount_cap_percent: float = 10.0

settings = Settings()
