import pytest

from leave_app.balance import get_leave_balance


def test_no_requests_means_full_allowance_remaining():
    balance = get_leave_balance(20, [])
    assert balance["remaining"] == 20
    assert balance["approved"] == 0
    assert balance["pending"] == 0


def test_approved_leave_reduces_remaining():
    requests = [{"days": 5, "status": "approved"}]
    assert get_leave_balance(20, requests)["remaining"] == 15


def test_pending_leave_is_held_against_the_balance():
    requests = [{"days": 3, "status": "pending"}]
    balance = get_leave_balance(20, requests)
    assert balance["pending"] == 3
    assert balance["remaining"] == 17


def test_rejected_leave_is_ignored():
    requests = [{"days": 4, "status": "rejected"}]
    assert get_leave_balance(20, requests)["remaining"] == 20


def test_mixed_requests_are_added_up_correctly():
    requests = [
        {"days": 5, "status": "approved"},
        {"days": 2, "status": "pending"},
        {"days": 3, "status": "rejected"},
    ]
    balance = get_leave_balance(20, requests)
    assert balance == {"allowance": 20, "approved": 5, "pending": 2, "remaining": 13}


def test_half_days_are_supported():
    requests = [{"days": 0.5, "status": "approved"}]
    assert get_leave_balance(20, requests)["remaining"] == 19.5


def test_negative_allowance_is_rejected():
    with pytest.raises(ValueError):
        get_leave_balance(-1, [])


def test_zero_day_request_is_rejected():
    with pytest.raises(ValueError):
        get_leave_balance(20, [{"days": 0, "status": "approved"}])


def test_unknown_status_is_rejected():
    with pytest.raises(ValueError):
        get_leave_balance(20, [{"days": 1, "status": "maybe"}])
