"""ESS-2: work out how much leave an employee has left."""

VALID_STATUSES = ("approved", "pending", "rejected")


def get_leave_balance(allowance, requests):
    """Return the leave balance for one employee.

    allowance: total days of leave the employee gets in the year.
    requests: list of leave requests, each like {"days": 2, "status": "approved"}.

    Approved and pending requests both use up leave (pending days are held
    until a manager decides). Rejected requests do not count.
    """
    if allowance < 0:
        raise ValueError("Allowance cannot be negative")

    approved = 0
    pending = 0
    for request in requests:
        days = request["days"]
        status = request["status"]

        if days <= 0:
            raise ValueError("Leave days must be more than zero")
        if status not in VALID_STATUSES:
            raise ValueError(f"Unknown leave status: {status}")

        if status == "approved":
            approved += days
        elif status == "pending":
            pending += days

    return {
        "allowance": allowance,
        "approved": approved,
        "pending": pending,
        "remaining": allowance - approved - pending,
    }
