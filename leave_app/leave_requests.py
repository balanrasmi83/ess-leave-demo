"""ESS-4: submit a leave request and see its status."""

from datetime import timedelta

from leave_app.balance import get_leave_balance


def count_working_days(start_date, end_date):
    """Count Monday to Friday days between two dates, including both ends."""
    days = 0
    current = start_date
    while current <= end_date:
        if current.weekday() < 5:  # 0 = Monday ... 4 = Friday
            days += 1
        current += timedelta(days=1)
    return days


def remaining_balance(employee_id, leave_type, allowances, requests):
    """Days this employee has left for one leave type (own requests only)."""
    own_requests = [
        r
        for r in requests
        if r["employee_id"] == employee_id and r["leave_type"] == leave_type
    ]
    return get_leave_balance(allowances[leave_type], own_requests)["remaining"]


def submit_leave_request(
    employee_id, leave_type, start_date, end_date, allowances, requests
):
    """Create a new pending leave request, or raise ValueError if not allowed.

    allowances: days per leave type, e.g. {"annual": 20, "sick": 10}.
    requests: all existing requests (any employee).
    """
    if leave_type not in allowances:
        raise ValueError(f"Unknown leave type: {leave_type}")
    if end_date < start_date:
        raise ValueError("End date cannot be before start date")

    days = count_working_days(start_date, end_date)
    if days == 0:
        raise ValueError("Request has no working days")

    remaining = remaining_balance(employee_id, leave_type, allowances, requests)
    if days > remaining:
        raise ValueError("Not enough leave balance")

    return {
        "employee_id": employee_id,
        "leave_type": leave_type,
        "start_date": start_date,
        "end_date": end_date,
        "days": days,
        "status": "pending",
    }


def list_my_requests(employee_id, requests):
    """Return only this employee's requests, so they can see each status."""
    return [r for r in requests if r["employee_id"] == employee_id]
