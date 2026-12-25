from datetime import date

from provisioning.models import NewHireRequest
from provisioning.workflow import offboard, onboard


def test_onboard_creates_user_with_department_groups(directory, audit):
    request = NewHireRequest(
        first_name="New", last_name="Hire", department="engineering",
        title="Software Engineer", start_date=date(2026, 1, 5),
    )
    result = onboard(request, directory, audit)

    assert result.username == "nhire"
    assert directory.user_exists("nhire")
    assert set(result.groups_added) >= {"all-staff", "engineering", "vpn-access"}
    assert audit.for_user("nhire")[0]["action"] == "onboard"


def test_onboard_collision_gets_numbered_username(directory, audit):
    base = NewHireRequest(
        first_name="Dup", last_name="User", department="sales",
        title="Rep", start_date=date(2026, 1, 5),
    )
    first = onboard(base, directory, audit)
    second = onboard(base, directory, audit)
    assert first.username == "duser"
    assert second.username == "duser2"


def test_offboard_removes_groups_and_disables(directory, audit):
    request = NewHireRequest(
        first_name="Leaving", last_name="Soon", department="finance",
        title="Analyst", start_date=date(2026, 1, 5),
    )
    provisioned = onboard(request, directory, audit)

    result = offboard(provisioned.username, directory, audit, manager_email="mgr@example.test")

    assert result.disabled
    assert directory.is_disabled(provisioned.username)
    assert directory.groups_for(provisioned.username) == []
    assert set(result.groups_removed) >= {"all-staff", "finance", "vpn-access"}
