# TP 3 — Student Team Report: TDD Relay & CampusPay

**Course:** Engineering Tools — Session 3 (CM3) **Institution:** EPITA — School of Engineering and Computer Science **Instructor:** Ismail Lachheb

---

## 👥 Team Information

| Role | Student Full Name | EPITA Login | GitHub Username | Assigned Lead Responsibility |
| :---- | :---- | :---- | :---- | :---- |
| Student A | Vindhya Rani SIRIPROLU | [vindhya-rani.siriprolu@epita.fr](mailto:vindhya-rani.siriprolu@epita.fr) | svindhyar | Cycle 1 tests, cycle 3 logic and cycle 3 tests |
| Student B | Pranathi reddy NALLA | [pranathi-reddy.nalla@epita.fr](mailto:pranathi-reddy.nalla@epita.fr) | pranathireddynalla-hub | Cycle 2 tests, cycle 1 logic and cycle 2 logic |

Group DSA GROUP 2 (from the template, unconfirmed)

- **GitHub repository** https\://github.com/svindhyar/campuspay

Two contributors uploaded the project to GitHub. The links below show when the completed files were uploaded. In cycles 1 and 3, the implementation was uploaded before the completed tests. The shared history does not establish a separate failing and passing commit for each cycle.

---

## Part 1: Scaffolding, PyTest Setup & Fixture Architecture

### 1\. PyTest Fixture Lifecycle (`yield` vs `return`)

*Explain why your `empty_repo` fixture in `conftest.py` uses `yield` instead of a plain `return`. Describe what happens before the `yield`, during test execution, and after the `yield`:*

> **Answer:** Before each test create a new WalletRepository. pytest gives that repository to the test and pauses the fixture. When the test finishes, even if an assertion fails, pytest resumes the fixture and calls repo.clear(). A plain return would end the function before cleanup.

### 2\. State Isolation & Flaky Tests

*Why is state isolation between tests critical? What would happen if `empty_repo` were scoped as `scope="session"` and tests mutated the same dictionary without cleanup?*

> **Answer:** Each test needs a starting balance. If a session kept Alice’s balance after a transfer, the next test could start with 3500 cents instead of 5000\. Adding Alice again could also raise DuplicateAccountError.&nbsp;

---

## Part 2: TDD Cycle 1 — Models, Validation & Parametrization

**Tests Lead (RED):** Student A **Logic Implementer (GREEN):** Student B

### 1\. Inventory of Tests Designed for Cycle 1

| Test Function Name | Targeted Function / Class | Assertion Type / Expected Behavior |
| :---- | :---- | :---- |
| `test_wallet_creation_valid` | `Wallet` | Valid attributes initialization |
| `test_wallet_creation_negative_balance_raises` | `Wallet` | `NegativeBalanceError` on negative balance |
| `test_calculate_discount_valid` | `calculate_discount` | Parametrized discount calculations |
| `test_calculate_discount_invalid_profile_raises` | `calculate_discount` | `InvalidProfileError` on unrecognized profile |
| `test_wallet_creation_invalid_profile_raises` | Wallet | Rejects an unknown profile |
| `test_calculate_discount_negative_amount_raises` | calculate\_discount | Rejects a negative price |

### 2\. Parametrized Discount Matrix

Each row runs independently. If one fails, pytest shows the exact inputs and still runs the other rows.

```py
@pytest.mark.parametrize(
    "amount_cents, profile, expected_discount",
    [
        (1000, "boursier", 200),
        (1555, "boursier", 311),
        (1003, "boursier", 201),
        (1000, "standard", 0),
        (0, "boursier", 0),
        (0, "standard", 0),
    ],
)
def test_calculate_discount_valid(amount_cents, profile, expected_discount):
    assert calculate_discount(amount_cents, profile) == expected_discount
```

### 3. Git history

- **Wallet implementation** [`b69a514`](https://github.com/svindhyar/campuspay/commit/b69a51472cf0592a72bb4f4b7bfce7dcd759d1d0) — `Add files via upload`
- **Wallet tests** [`de09e46`](https://github.com/svindhyar/campuspay/commit/de09e463b5b116e0dc4be895fe5c0a30ebdc7f7a) — `Add files via upload`

---

## Part 3: TDD Cycle 2 — In-Memory Store & Atomic Transfers

**Tests Lead (RED):** Student B **Logic Implementer (GREEN):** Student B

### 1\. Inventory of Tests Designed for Cycle 2

| Test Function Name | Targeted Requirement | Expected Behavior |
| :---- | :---- | :---- |
| `test_add_and_get_wallet` | Storage & Retrieval | Store and retrieve wallet by ID |
| `test_add_duplicate_wallet_raises` | Deduplication | `DuplicateAccountError` on existing ID |
| `test_transfer_success` | Transfer logic | Funds moved accurately between accounts |
| `test_transfer_insufficient_funds_leaves_balances_untouched` | Atomicity guarantee | State unchanged on transfer failure |
| `test_get_nonexistent_wallet_raises` | Lookup | Raises AccountNotFoundError |
| `test_transfer_negative_amount_raises` | Transfer amount | Rejects negative values |
| `test_transfer_to_self_raises` | Recipient | Rejects the sender’s own ID |
| `test_transfer_unknown_account_raises` | Sender | Rejects an unknown ID |
| `test_zero_transfer_raises` | Transfer amount | Rejects zero |
| `test_missing_recipient_keeps_sender_balance` | Recipient | No debit on lookup failure |

### 2\. Atomic Transfer Verification

Bob has only 2000 cents. After the failed transfer, the test checks both wallets.

```py
def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob.epita", "alice.epita", 9999)

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000
```

### 3. Git history

- **Repository, fixtures and transfer tests** [`8ba0b8d`](https://github.com/svindhyar/campuspay/commit/8ba0b8deabc7ebddb65b1ac67ca5144bb170bf55) — `source files`

The implementation and tests were uploaded in the same commit.

---

## Part 4: TDD Cycle 3 — External Isolation & Mocking with `monkeypatch`

**Tests Lead (RED):** Student A **Logic Implementer (GREEN):** Student A

### 1\. Inventory of Tests Designed for Cycle 3

| Test Function Name | Mock Target | Simulating Scenario |
| :---- | :---- | :---- |
| `test_notification_missing_api_key_raises` | `monkeypatch.delenv` | Missing `CAMPUSPAY_API_KEY` |
| `test_notification_success_mocked` | `monkeypatch.setattr` | Fake HTTP 200 without network |
| `test_notification_network_failure_handled` | `monkeypatch.setattr` | `requests.exceptions.ConnectionError` |
| `test_pay_with_discount_success` | Mocked post \+ funded repo | End-to-end payment with discount |
| `test_notification_http_500_raises` | requests.post | Converts HTTP 500 to NotificationFailedError |
| `test_pay_with_discount_insufficient_funds_raises` | Funded repository | Bob keeps his 2000 cents |

### 2\. Network Isolation Proof

*Explain how your test proves that no real network packets were transmitted during test runs:*

> **Answer:** The service tests remove requests.sessions.Session.request for each test, so an accidental real Requests call fails locally. monkeypatch.setattr replaces requests.post with a Python function that records the arguments and returns a fake response.

### 3. Git history

- **Payment service implementation** [`b69a514`](https://github.com/svindhyar/campuspay/commit/b69a51472cf0592a72bb4f4b7bfce7dcd759d1d0) — `Add files via upload`
- **Notification and payment tests** [`de09e46`](https://github.com/svindhyar/campuspay/commit/de09e463b5b116e0dc4be895fe5c0a30ebdc7f7a) — `Add files via upload`

---

## Part 5: Quality Gate & Coverage Report

The first 24 tests covered every branch. Cycle 4 added a fractional discount that rounds up (200.6 to 201 cents), a zero transfer and a missing recipient. The final run used this command.

```sh
uv run pytest --cov=src --cov-branch --cov-report=term-missing
```

&nbsp;

```
============================= test session starts ==============================
platform darwin -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0 -- ./.venv/bin/python
cachedir: .pytest_cache
rootdir: .
configfile: pyproject.toml
testpaths: tests
plugins: cov-7.1.0
collecting ... collected 27 items

tests/test_repository.py::test_add_and_get_wallet PASSED                 [  3%]
tests/test_repository.py::test_add_duplicate_wallet_raises PASSED        [  7%]
tests/test_repository.py::test_get_nonexistent_wallet_raises PASSED      [ 11%]
tests/test_repository.py::test_transfer_success PASSED                   [ 14%]
tests/test_repository.py::test_transfer_insufficient_funds_leaves_balances_untouched PASSED [ 18%]
tests/test_repository.py::test_transfer_negative_amount_raises PASSED    [ 22%]
tests/test_repository.py::test_transfer_to_self_raises PASSED            [ 25%]
tests/test_repository.py::test_transfer_unknown_account_raises PASSED    [ 29%]
tests/test_repository.py::test_zero_transfer_raises PASSED               [ 33%]
tests/test_repository.py::test_missing_recipient_keeps_sender_balance PASSED [ 37%]
tests/test_service.py::test_notification_missing_api_key_raises PASSED   [ 40%]
tests/test_service.py::test_notification_success_mocked PASSED           [ 44%]
tests/test_service.py::test_notification_network_failure_handled PASSED  [ 48%]
tests/test_service.py::test_notification_http_500_raises PASSED          [ 51%]
tests/test_service.py::test_pay_with_discount_success PASSED             [ 55%]
tests/test_service.py::test_pay_with_discount_insufficient_funds_raises PASSED [ 59%]
tests/test_wallet.py::test_wallet_creation_valid PASSED                  [ 62%]
tests/test_wallet.py::test_wallet_creation_negative_balance_raises PASSED [ 66%]
tests/test_wallet.py::test_wallet_creation_invalid_profile_raises PASSED [ 70%]
tests/test_wallet.py::test_calculate_discount_valid[1000-boursier-200] PASSED [ 74%]
tests/test_wallet.py::test_calculate_discount_valid[1555-boursier-311] PASSED [ 77%]
tests/test_wallet.py::test_calculate_discount_valid[1003-boursier-201] PASSED [ 81%]
tests/test_wallet.py::test_calculate_discount_valid[1000-standard-0] PASSED [ 85%]
tests/test_wallet.py::test_calculate_discount_valid[0-boursier-0] PASSED [ 88%]
tests/test_wallet.py::test_calculate_discount_valid[0-standard-0] PASSED [ 92%]
tests/test_wallet.py::test_calculate_discount_negative_amount_raises PASSED [ 96%]
tests/test_wallet.py::test_calculate_discount_invalid_profile_raises PASSED [100%]

================================ tests coverage ================================
_______________ coverage: platform darwin, python 3.14.7-final-0 _______________

Name                          Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------------------
src/campuspay/__init__.py         5      0      0      0   100%
src/campuspay/exceptions.py      16      0      0      0   100%
src/campuspay/repository.py      28      0     10      0   100%
src/campuspay/service.py         31      0      6      0   100%
src/campuspay/wallet.py          19      0     10      0   100%
-------------------------------------------------------------------------
TOTAL                            99      0     26      0   100%
Required test coverage of 85.0% reached. Total coverage: 100.00%
============================== 27 passed in 0.05s ==============================
```

- **Final Branch Coverage Percentage:** `100% (26 of 26 branches)`