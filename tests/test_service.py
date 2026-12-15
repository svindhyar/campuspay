from types import SimpleNamespace

import pytest
import requests

from campuspay import (
    InsufficientFundsError,
    MissingApiKeyError,
    NotificationFailedError,
    PaymentService,
)


@pytest.fixture(autouse=True)
def block_network(monkeypatch):
    # A forgotten mock should fail the test before requests can send anything.
    monkeypatch.delattr(requests.sessions.Session, "request")


def test_notification_missing_api_key_raises(monkeypatch, empty_repo):
    monkeypatch.delenv("CAMPUSPAY_API_KEY", raising=False)
    service = PaymentService(empty_repo)
    with pytest.raises(MissingApiKeyError):
        service.send_payment_notification("alice.epita", 500, "Coffee")


def test_notification_success_mocked(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")
    service = PaymentService(empty_repo)
    calls = []

    def fake_post(url, headers, json, timeout):
        calls.append(url)
        assert headers == {"Authorization": "Bearer test_secret_123"}
        assert json == {
            "student_id": "alice.epita",
            "amount_cents": 1500,
            "message": "Cafeteria lunch",
        }
        assert timeout == 5.0
        return SimpleNamespace(status_code=200)

    monkeypatch.setattr(requests, "post", fake_post)
    result = service.send_payment_notification("alice.epita", 1500, "Cafeteria lunch")
    assert result is True
    assert calls == [service.notification_url]


def test_notification_network_failure_handled(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")

    def fake_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Network down")

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(empty_repo)
    with pytest.raises(NotificationFailedError, match="Failed to reach notification gateway"):
        service.send_payment_notification("alice.epita", 500, "Coffee")


def test_notification_http_500_raises(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")

    def fake_post(*args, **kwargs):
        return SimpleNamespace(status_code=500)

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(empty_repo)
    with pytest.raises(NotificationFailedError, match="HTTP error: 500"):
        service.send_payment_notification("alice.epita", 500, "Coffee")


def test_pay_with_discount_success(monkeypatch, funded_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    notifications = []

    def fake_post(url, headers, json, timeout):
        notifications.append(json)
        return SimpleNamespace(status_code=200)

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(funded_repo)
    charged = service.pay_with_discount("alice.epita", 1000, "Algorithms Book")

    assert charged == 800
    assert funded_repo.get_wallet("alice.epita").balance_cents == 4200
    assert len(notifications) == 1
    assert notifications[0]["student_id"] == "alice.epita"
    assert notifications[0]["amount_cents"] == 800
    assert "Algorithms Book" in notifications[0]["message"]


def test_pay_with_discount_insufficient_funds_raises(monkeypatch, funded_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    service = PaymentService(funded_repo)
    with pytest.raises(InsufficientFundsError):
        service.pay_with_discount("bob.epita", 5000, "Computer monitor")
    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
