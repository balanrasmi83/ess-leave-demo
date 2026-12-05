"""ESS-5: managers approve or reject their team's leave requests."""

DECISIONS = {"approve": "approved", "reject": "rejected"}


def pending_for_manager(manager_id, teams, requests):
    """Return the pending requests of this manager's own team only."""
    team = teams.get(manager_id, [])
    return [r for r in requests if r["employee_id"] in team and r["status"] == "pending"]


def decide_request(manager_id, request, decision, teams, comment=""):
    """Approve or reject a pending request and return the updated copy."""
    if decision not in DECISIONS:
        raise ValueError(f"Unknown decision: {decision}")
    if request["employee_id"] not in teams.get(manager_id, []):
        raise ValueError("Managers can only decide requests from their own team")
    if request["status"] != "pending":
        raise ValueError("Only pending requests can be decided")

    decided = dict(request)
    decided["status"] = DECISIONS[decision]
    decided["decided_by"] = manager_id
    decided["comment"] = comment
    return decided


def build_notification(request):
    """Write the message that tells the employee about the decision."""
    if request["status"] == "pending":
        raise ValueError("Request has no decision yet")

    message = (
        f"Your {request['leave_type']} leave request "
        f"({request['days']} days) was {request['status']}."
    )
    if request.get("comment"):
        message += f" Manager comment: {request['comment']}"
    return {"to": request["employee_id"], "message": message}
