"""
provisioning/password.py

Generate a one-time temporary password for a new account. It's meant
to be read off a ticket and typed once, then changed — not memorized,
so it optimizes for being unambiguous (no 0/O or 1/l) over being
short.
"""

from __future__ import annotations

import secrets
import string

_AMBIGUOUS = set("0O1lI")
_LETTERS = "".join(c for c in string.ascii_letters if c not in _AMBIGUOUS)
_DIGITS = "".join(c for c in string.digits if c not in _AMBIGUOUS)
_SYMBOLS = "!@#$%^&*"


def generate_temp_password(length: int = 14) -> str:
    """
    A random password guaranteed to contain at least one lowercase
    letter, one uppercase letter, one digit, and one symbol.
    """
    if length < 4:
        raise ValueError("length must be at least 4 to fit one of each character class")

    required = [
        secrets.choice([c for c in _LETTERS if c.islower()]),
        secrets.choice([c for c in _LETTERS if c.isupper()]),
        secrets.choice(_DIGITS),
        secrets.choice(_SYMBOLS),
    ]
    pool = _LETTERS + _DIGITS + _SYMBOLS
    rest = [secrets.choice(pool) for _ in range(length - len(required))]

    password = required + rest
    secrets.SystemRandom().shuffle(password)
    return "".join(password)
