import pytest

from leave_app.approvals import build_notification, decide_request, pending_for_manager
from leave_app.leave_requests import remaining_balance

TEAMS = {"mgr1": ["emp1", "emp2"], "mgr2": ["emp3"]}
ALLOWANCES = {"annual": 20, "sick": 10}


def make_request(employee_id, status="pending", days=3, leave_type="annual"):
    return {
        "employee_id": employee_id,
        "leave_type": leave_type,
        "days": days,
        "status": status,
    }


def test_manager_sees_pending_requests_from_own_team_only():
    requests = [make_request("emp1"), make_request("emp2"), make_request("emp3")]
    seen = pending_for_manager("mgr1", TEAMS, requests)
    assert [r["employee_id"] for r in seen] == ["emp1", "emp2"]


def test_decided_requests_are_not_listed_as_pending():
    requests = [make_request("emp1", "approved"), make_request("emp2", "pending")]
    seen = pending_for_manager("mgr1", TEAMS, requests)
    assert [r["employee_id"] for r in seen] == ["emp2"]


def test_approving_sets_status_and_records_the_manager():
    decided = decide_request("mgr1", make_request("emp1"), "approve", TEAMS)
    assert decided["status"] == "approved"
    assert decided["decided_by"] == "mgr1"


def test_rejecting_keeps_the_comment():
    decided = decide_request(
        "mgr1", make_request("emp1"), "reject", TEAMS, comment="Team is short that week"
    )
    assert decided["status"] == "rejected"
    assert decided["comment"] == "Team is short that week"


def test_comment_is_optional():
    decided = decide_request("mgr1", make_request("emp1"), "approve", TEAMS)
    assert decided["comment"] == ""


def test_manager_cannot_decide_another_teams_request():
    with pytest.raises(ValueError, match="own team"):
        decide_request("mgr1", make_request("emp3"), "approve", TEAMS)


def test_unknown_decision_is_rejected():
    with pytest.raises(ValueError, match="Unknown decision"):
        decide_request("mgr1", make_request("emp1"), "maybe", TEAMS)


def test_a_request_cannot_be_decided_twice():
    with pytest.raises(ValueError, match="pending"):
        decide_request("mgr1", make_request("emp1", "approved"), "reject", TEAMS)


def test_deciding_does_not_change_the_original_request():
    original = make_request("emp1")
    decide_request("mgr1", original, "approve", TEAMS)
    assert original["status"] == "pending"


def test_approving_keeps_the_days_deducted_from_the_balance():
    request = make_request("emp1", days=4)
    before = remaining_balance("emp1", "annual", ALLOWANCES, [request])
    decided = decide_request("mgr1", request, "approve", TEAMS)
    after = remaining_balance("emp1", "annual", ALLOWANCES, [decided])
    assert before == 16
    assert after == 16


def test_rejected_request_gives_the_days_back():
    request = make_request("emp1", days=4)
    decided = decide_request("mgr1", request, "reject", TEAMS)
    assert remaining_balance("emp1", "annual", ALLOWANCES, [decided]) == 20


def test_notification_for_an_approval():
    decided = decide_request("mgr1", make_request("emp1", days=2), "approve", TEAMS)
    note = build_notification(decided)
    assert note["to"] == "emp1"
    assert note["message"] == "Your annual leave request (2 days) was approved."


def test_notification_includes_the_managers_comment():
    decided = decide_request(
        "mgr1", make_request("emp1", days=2), "reject", TEAMS, comment="Please move it"
    )
    note = build_notification(decided)
    assert note["message"].endswith("Manager comment: Please move it")


def test_notification_needs_a_decision():
    with pytest.raises(ValueError, match="no decision"):
        build_notification(make_request("emp1"))
