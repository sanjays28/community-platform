# Test cases for the rule float-with-money (W1-S0-09). Not application code; never run.
from sqlalchemy import BigInteger, Column, Float


# ruleid: float-with-money
total_paise: float = 0.0


# ruleid: float-with-money
def pay(amount: float):
    return amount


# ruleid: float-with-money
def total_amount() -> float:
    return 1


def convert(amount_paise, latency_ms, User):
    # ruleid: float-with-money
    x = float(amount_paise)
    # ruleid: float-with-money
    balance = float(1)
    # ok: float-with-money
    y = float(latency_ms)
    return x, balance, y


class Model:
    # ruleid: float-with-money
    fee_paise = Column(Float)
    # ok: float-with-money
    price_paise = Column(BigInteger)


# ok: float-with-money
total_count: int = 0
# ok: float-with-money
ratio: float = 0.5


# ok: float-with-money
feedback_score: float = 0.5
# ok: float-with-money
feeding_ratio: float = 0.1
# ruleid: float-with-money
amount_due: float = 0.0
# ruleid: float-with-money
fee: float = 0.0
