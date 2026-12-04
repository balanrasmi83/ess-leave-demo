from datetime import date

import pytest

from leave_app.leave_requests import (
    count_working_days,
    list_my_requests,
    remaining_balance,
    submit_leave_request,
)

ALLOWANCES = {"annual": 20, "sick": 10}

MON = date(2026, 12, 7)
FRI = date(2026, 12, 11)
NEXT_MON = date(2026, 12, 14)
SAT = date(2026, 12, 12)
SUN = date(2026, 12, 13)


def test_working_days_in_a_normal_week():
    assert count_working_days(MON, FRI) == 5


def test_weekends_are_not_counted():
    assert count_working_days(FRI, NEXT_MON) == 2


def test_weekend_only_range_has_no_working_days():
    assert count_working_days(SAT, SUN) == 0


def test_valid_request_is_created_as_pending():
    request = submit_leave_request("emp1", "annual", MON, FRI, ALLOWANCES, [])
    assert request["status"] == "pending"
    assert request["days"] == 5
    assert request["employee_id"] == "emp1"
    assert request["leave_type"] == "annual"


def test_end_date_before_start_date_is_rejected():
    with pytest.raises(ValueError, match="End date"):
        submit_leave_request("emp1", "annual", FRI, MON, ALLOWANCES, [])


def test_request_over_the_remaining_balance_is_rejected():
    with pytest.raises(ValueError, match="balance"):
        submit_leave_request("emp1", "annual", MON, FRI, {"annual": 4}, [])


def test_request_exactly_equal_to_balance_is_allowed():
    request = submit_leave_request("emp1", "annual", MON, FRI, {"annual": 5}, [])
    assert request["days"] == 5


def test_existing_pending_request_counts_against_the_balance():
    existing = [
        {"employee_id": "emp1", "leave_type": "annual", "days": 3, "status": "pending"}
    ]
    with pytest.raises(ValueError, match="balance"):
        submit_leave_request("emp1", "annual", MON, FRI, {"annual": 6}, existing)


def test_rejected_request_does_not_use_up_balance():
    existing = [
        {"employee_id": "emp1", "leave_type": "annual", "days": 3, "status": "rejected"}
    ]
    request = submit_leave_request("emp1", "annual", MON, FRI, {"annual": 6}, existing)
    assert request["days"] == 5


def test_other_employees_requests_do_not_reduce_my_balance():
    existing = [
        {"employee_id": "emp2", "leave_type": "annual", "days": 15, "status": "approved"}
    ]
    assert remaining_balance("emp1", "annual", ALLOWANCES, existing) == 20


def test_each_leave_type_has_its_own_balance():
    existing = [
        {"employee_id": "emp1", "leave_type": "sick", "days": 10, "status": "approved"}
    ]
    assert remaining_balance("emp1", "sick", ALLOWANCES, existing) == 0
    assert remaining_balance("emp1", "annual", ALLOWANCES, existing) == 20


def test_unknown_leave_type_is_rejected():
    with pytest.raises(ValueError, match="leave type"):
        submit_leave_request("emp1", "holiday", MON, FRI, ALLOWANCES, [])


def test_weekend_only_request_is_rejected():
    with pytest.raises(ValueError, match="working days"):
        submit_leave_request("emp1", "annual", SAT, SUN, ALLOWANCES, [])


def test_employee_sees_only_their_own_requests_with_status():
    requests = [
        {"employee_id": "emp1", "leave_type": "annual", "days": 2, "status": "approved"},
        {"employee_id": "emp2", "leave_type": "annual", "days": 1, "status": "pending"},
        {"employee_id": "emp1", "leave_type": "sick", "days": 1, "status": "rejected"},
    ]
    mine = list_my_requests("emp1", requests)
    assert [r["status"] for r in mine] == ["approved", "rejected"]
