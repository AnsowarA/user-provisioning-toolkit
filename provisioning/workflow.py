"""
provisioning/workflow.py

Ties username generation, password generation, directory operations
and the audit log together into the two things a help desk ticket
actually asks for: "set up this new hire" and "this person left,
lock them out."
"""

from __future__ import annotations

from provisioning.audit import AuditLog
from provisioning.directory import Directory
from provisioning.models import NewHireRequest, OffboardResult, ProvisionResult
from provisioning.password import generate_temp_password
from provisioning.username import unique_username

# Every employee lands in this group regardless of department.
BASE_GROUPS = ("all-staff",)

# Department -> extra groups a new hire in that department needs.
DEPARTMENT_GROUPS: dict[str, tuple[str, ...]] = {
    "engineering": ("engineering", "vpn-access"),
    "sales": ("sales", "crm-access"),
    "finance": ("finance", "vpn-access"),
}


def onboard(request: NewHireRequest, directory: Directory, audit: AuditLog) -> ProvisionResult:
    username = unique_username(
        request.first_name, request.last_name, exists=directory.user_exists
    )
    password = generate_temp_password()

    directory.create_user(
        username=username,
        first_name=request.first_name,
        last_name=request.last_name,
        department=request.department,
        title=request.title,
        password=password,
    )

    groups = BASE_GROUPS + DEPARTMENT_GROUPS.get(request.department.lower(), ()) + request.groups
    for group in groups:
        directory.add_to_group(username, group)

    home_directory = f"/home/{username}"

    audit.record(
        "onboard",
        username,
        {"full_name": request.full_name, "department": request.department, "groups": list(groups)},
    )

    return ProvisionResult(
        username=username,
        dn=directory.user_dn(username),
        temp_password=password,
        groups_added=groups,
        home_directory=home_directory,
    )


def offboard(username: str, directory: Directory, audit: AuditLog, *, manager_email: str | None = None) -> OffboardResult:
    groups = tuple(directory.groups_for(username))
    for group in groups:
        directory.remove_from_group(username, group)

    directory.disable_user(username)

    audit.record("offboard", username, {"groups_removed": list(groups), "manager_notified": manager_email})

    return OffboardResult(
        username=username,
        disabled=True,
        groups_removed=groups,
        manager_notified=manager_email,
    )
