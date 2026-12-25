from datetime import datetime

from provisioning.audit import AuditLog


def test_record_then_read_all(tmp_path):
    log = AuditLog(tmp_path / "audit.log")
    log.record("onboard", "jsmith", {"department": "engineering"}, now=datetime(2026, 1, 5, 9, 0))
    entries = log.read_all()
    assert len(entries) == 1
    assert entries[0]["username"] == "jsmith"
    assert entries[0]["action"] == "onboard"


def test_for_user_filters_by_username(tmp_path):
    log = AuditLog(tmp_path / "audit.log")
    log.record("onboard", "jsmith", {}, now=datetime(2026, 1, 5, 9, 0))
    log.record("onboard", "rjones", {}, now=datetime(2026, 1, 5, 9, 5))
    log.record("offboard", "jsmith", {}, now=datetime(2026, 2, 1, 9, 0))
    assert len(log.for_user("jsmith")) == 2
    assert len(log.for_user("rjones")) == 1


def test_read_all_on_missing_file_returns_empty(tmp_path):
    log = AuditLog(tmp_path / "missing.log")
    assert log.read_all() == []
