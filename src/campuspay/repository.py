from campuspay.exceptions import (
    AccountNotFoundError,
    DuplicateAccountError,
    InsufficientFundsError,
)
from campuspay.wallet import Wallet


class WalletRepository:
    def __init__(self) -> None:
        self._wallets: dict[str, Wallet] = {}

    def add_wallet(self, wallet: Wallet) -> None:
        if wallet.student_id in self._wallets:
            raise DuplicateAccountError(wallet.student_id)
        self._wallets[wallet.student_id] = wallet

    def get_wallet(self, student_id: str) -> Wallet:
        if student_id not in self._wallets:
            raise AccountNotFoundError(student_id)
        return self._wallets[student_id]

    def clear(self) -> None:
        self._wallets.clear()

    def count(self) -> int:
        return len(self._wallets)

    def transfer(self, from_id: str, to_id: str, amount_cents: int) -> None:
        if amount_cents <= 0:
            raise ValueError("Transfer amount must be positive")
        if from_id == to_id:
            raise ValueError("Choose a different recipient")

        # Check both accounts before changing either balance.
        sender = self.get_wallet(from_id)
        recipient = self.get_wallet(to_id)
        if sender.balance_cents < amount_cents:
            raise InsufficientFundsError(from_id)

        sender.balance_cents -= amount_cents
        recipient.balance_cents += amount_cents
