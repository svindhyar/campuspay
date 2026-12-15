import pytest

from campuspay import (
    AccountNotFoundError,
    DuplicateAccountError,
    InsufficientFundsError,
    Wallet,
)


def test_add_and_get_wallet(empty_repo):
    wallet = Wallet("charlie.epita", 3000)
    empty_repo.add_wallet(wallet)
    assert empty_repo.get_wallet("charlie.epita") == wallet
    assert empty_repo.count() == 1


def test_add_duplicate_wallet_raises(empty_repo):
    empty_repo.add_wallet(Wallet("charlie.epita", 1000))
    with pytest.raises(DuplicateAccountError):
        empty_repo.add_wallet(Wallet("charlie.epita", 2000))
    assert empty_repo.get_wallet("charlie.epita").balance_cents == 1000


def test_get_nonexistent_wallet_raises(empty_repo):
    with pytest.raises(AccountNotFoundError):
        empty_repo.get_wallet("ghost.user")


def test_transfer_success(funded_repo):
    funded_repo.transfer("alice.epita", "bob.epita", 1500)
    assert funded_repo.get_wallet("alice.epita").balance_cents == 3500
    assert funded_repo.get_wallet("bob.epita").balance_cents == 3500


def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob.epita", "alice.epita", 9999)

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000


def test_transfer_negative_amount_raises(funded_repo):
    with pytest.raises(ValueError):
        funded_repo.transfer("alice.epita", "bob.epita", -500)


def test_transfer_to_self_raises(funded_repo):
    with pytest.raises(ValueError):
        funded_repo.transfer("alice.epita", "alice.epita", 500)


def test_transfer_unknown_account_raises(funded_repo):
    with pytest.raises(AccountNotFoundError):
        funded_repo.transfer("ghost.user", "alice.epita", 500)


def test_zero_transfer_raises(funded_repo):
    with pytest.raises(ValueError):
        funded_repo.transfer("alice.epita", "bob.epita", 0)


def test_missing_recipient_keeps_sender_balance(funded_repo):
    with pytest.raises(AccountNotFoundError):
        funded_repo.transfer("alice.epita", "ghost.user", 500)
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000
