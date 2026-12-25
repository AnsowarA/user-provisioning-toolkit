"""
provisioning/username.py

Generate a login username from a person's name, handling the case
where that name is already taken by appending a number — the same
problem every directory eventually hits once two "jsmith"s exist.
"""

from __future__ import annotations

import re
from collections.abc import Callable

_NON_ALNUM = re.compile(r"[^a-z0-9]")


def base_username(first_name: str, last_name: str) -> str:
    """first initial + last name, lowercased, punctuation stripped. 'O'Brien' -> jobrien."""
    raw = f"{first_name[0]}{last_name}".lower()
    return _NON_ALNUM.sub("", raw)


def unique_username(
    first_name: str,
    last_name: str,
    *,
    exists: Callable[[str], bool],
    max_attempts: int = 100,
) -> str:
    """
    Return a username that `exists` says is not already taken, appending
    2, 3, 4... to the base username until one is free.
    """
    base = base_username(first_name, last_name)
    if not exists(base):
        return base

    for suffix in range(2, max_attempts + 1):
        candidate = f"{base}{suffix}"
        if not exists(candidate):
            return candidate

    raise RuntimeError(f"No free username found for {first_name} {last_name} after {max_attempts} attempts")
