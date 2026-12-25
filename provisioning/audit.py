"""
provisioning/audit.py

An append-only log of every provisioning action. Account lifecycle
changes are exactly the kind of thing that needs a paper trail: who
was onboarded or offboarded, when, and what was done to their account.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


class AuditLog:
    def __init__(self, path: Path) -> None:
        self.path = path

    def record(self, action: str, username: str, details: dict, *, now: datetime | None = None) -> None:
        entry = {
            "timestamp": (now or datetime.now()).isoformat(),
            "action": action,
            "username": username,
            "details": details,
        }
        with self.path.open("a") as f:
            f.write(json.dumps(entry) + "\n")

    def read_all(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def for_user(self, username: str) -> list[dict]:
        return [e for e in self.read_all() if e["username"] == username]
