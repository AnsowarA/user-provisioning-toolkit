"""
Shared fixtures for the LDAP-backed tests: a fresh Directory connection
per test, pointed at the OpenLDAP container compose.yaml starts.
"""

from __future__ import annotations

import os

import pytest

from provisioning.audit import AuditLog
from provisioning.directory import Directory, DirectoryConfig


@pytest.fixture
def directory() -> Directory:
    config = DirectoryConfig(
        host=os.environ.get("LDAP_HOST", "ldap://localhost"),
        bind_dn=os.environ.get("LDAP_BIND_DN", "cn=admin,dc=example,dc=test"),
        bind_password=os.environ.get("LDAP_BIND_PASSWORD", "admin"),
        base_dn=os.environ.get("LDAP_BASE_DN", "dc=example,dc=test"),
    )
    return Directory(config)


@pytest.fixture
def audit(tmp_path) -> AuditLog:
    return AuditLog(tmp_path / "audit.log")
