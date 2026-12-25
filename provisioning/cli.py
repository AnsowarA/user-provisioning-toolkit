"""
provisioning/cli.py

CLI entry point: `provision onboard` / `provision offboard` / `provision history`.
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date
from pathlib import Path

from provisioning.audit import AuditLog
from provisioning.directory import Directory, DirectoryConfig
from provisioning.models import NewHireRequest
from provisioning.workflow import offboard, onboard


def _directory_from_env() -> Directory:
    config = DirectoryConfig(
        host=os.environ.get("LDAP_HOST", "ldap://localhost"),
        bind_dn=os.environ.get("LDAP_BIND_DN", "cn=admin,dc=example,dc=test"),
        bind_password=os.environ.get("LDAP_BIND_PASSWORD", "admin"),
        base_dn=os.environ.get("LDAP_BASE_DN", "dc=example,dc=test"),
    )
    return Directory(config)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="provision")
    parser.add_argument("--audit-log", type=Path, default=Path("/tmp/provisioning-audit.log"))
    sub = parser.add_subparsers(dest="command", required=True)

    on = sub.add_parser("onboard")
    on.add_argument("first_name")
    on.add_argument("last_name")
    on.add_argument("department")
    on.add_argument("title")
    on.add_argument("--group", action="append", default=[], dest="groups")

    off = sub.add_parser("offboard")
    off.add_argument("username")
    off.add_argument("--manager-email")

    hist = sub.add_parser("history")
    hist.add_argument("username")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    audit = AuditLog(args.audit_log)

    if args.command == "history":
        for entry in audit.for_user(args.username):
            print(f"{entry['timestamp']}  {entry['action']:<10} {entry['details']}")
        return 0

    directory = _directory_from_env()

    if args.command == "onboard":
        request = NewHireRequest(
            first_name=args.first_name,
            last_name=args.last_name,
            department=args.department,
            title=args.title,
            start_date=date.today(),
            groups=tuple(args.groups),
        )
        result = onboard(request, directory, audit)
        print(f"Created {result.username} ({result.dn})")
        print(f"Temp password: {result.temp_password}")
        print(f"Groups: {', '.join(result.groups_added)}")
        print(f"Home directory: {result.home_directory}")

    elif args.command == "offboard":
        offboard_result = offboard(args.username, directory, audit, manager_email=args.manager_email)
        print(f"Disabled {offboard_result.username}")
        print(f"Removed from groups: {', '.join(offboard_result.groups_removed) or '(none)'}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
