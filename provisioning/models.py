"""
provisioning/models.py

The shape of a new hire's account request, and what provisioning
produces once it is applied to the directory.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True, slots=True)
class NewHireRequest:
    """What a help desk ticket for a new employee actually needs to specify."""

    first_name: str
    last_name: str
    department: str
    title: str
    start_date: date
    manager_username: str | None = None
    groups: tuple[str, ...] = field(default_factory=tuple)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


@dataclass(frozen=True, slots=True)
class ProvisionResult:
    username: str
    dn: str
    temp_password: str
    groups_added: tuple[str, ...]
    home_directory: str


@dataclass(frozen=True, slots=True)
class OffboardResult:
    username: str
    disabled: bool
    groups_removed: tuple[str, ...]
    manager_notified: str | None
