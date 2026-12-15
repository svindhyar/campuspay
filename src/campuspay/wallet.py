from dataclasses import dataclass

from campuspay.exceptions import InvalidProfileError, NegativeBalanceError

VALID_PROFILES = ("standard", "boursier")


@dataclass
class Wallet:
    student_id: str
    balance_cents: int
    profile: str = "standard"

    def __post_init__(self) -> None:
        if self.balance_cents < 0:
            raise NegativeBalanceError("Balance cannot be negative")
        if self.profile not in VALID_PROFILES:
            raise InvalidProfileError(self.profile)


def calculate_discount(amount_cents: int, profile: str) -> int:
    """Return the savings in cents."""
    if amount_cents < 0:
        raise ValueError("Amount cannot be negative")
    if profile not in VALID_PROFILES:
        raise InvalidProfileError(profile)
    if profile == "boursier":
        return round(amount_cents * 0.20)
    return 0
