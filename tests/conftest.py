import pytest

from campuspay import Wallet, WalletRepository


@pytest.fixture
def empty_repo():
    repo = WalletRepository()
    yield repo
    repo.clear()


@pytest.fixture
def funded_repo(empty_repo):
    empty_repo.add_wallet(Wallet("alice.epita", 5000, "boursier"))
    empty_repo.add_wallet(Wallet("bob.epita", 2000))
    return empty_repo
