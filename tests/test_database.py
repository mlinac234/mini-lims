import sqlite3
from datetime import datetime, timezone

import pytest

import database as db


@pytest.fixture
def conn():
    conn = db.connect(":memory:")
    db.init_db(conn)
    yield conn
    conn.close()


@pytest.fixture
def result_id(conn):
    sample = db.add_sample(conn, "W-1", "Tap", "2026-12-24T09:30", "luka")
    return db.add_result(conn, sample, "pH", 7.4, "luka")


def test_result_needs_existing_sample(conn):
    with pytest.raises(sqlite3.IntegrityError):
        db.add_result(conn, 999, "pH", 7.0, "luka")


def test_correction_is_logged(conn, result_id):
    db.correct_result(conn, result_id, 7.1, "ana", "Repeated measurement")
    log = db.get_audit_log(conn)
    assert len(log) == 1
    assert (log[0]["old_value"], log[0]["new_value"]) == (7.4, 7.1)
    assert log[0]["changed_by"] == "ana"


def test_correction_without_reason_changes_nothing(conn, result_id):
    with pytest.raises(sqlite3.IntegrityError):
        db.correct_result(conn, result_id, 7.1, "ana", " ")
    assert db.get_results(conn, 1)[0]["value"] == 7.4
    assert db.get_audit_log(conn) == []


@pytest.mark.parametrize("sql", [
    "DELETE FROM audit_log",
    "UPDATE audit_log SET new_value = 1",
])
def test_audit_log_is_append_only(conn, result_id, sql):
    db.correct_result(conn, result_id, 7.1, "ana", "Repeated measurement")
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        conn.execute(sql)


def test_transaction_saves_everything_or_nothing(conn):
    with pytest.raises(ValueError):
        with db.transaction(conn):
            sample = db.add_sample(conn, "W-2", "Tap", "2026-12-24T09:30", "luka")
            db.add_result(conn, sample, "Gold", 1, "luka")
    assert db.get_samples(conn) == []


# --- results cannot change behind the back of the audit trail ---

@pytest.mark.parametrize("sql", [
    "UPDATE results SET value = 1",
    "UPDATE results SET entered_by = 'someone else'",
    "DELETE FROM results",
    "INSERT OR REPLACE INTO results (sample_id, parameter_id, value, entered_by)"
    " SELECT sample_id, parameter_id, 1, 'luka' FROM results",
])
def test_result_cannot_change_without_audit_record(conn, result_id, sql):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(sql)
    assert db.get_results(conn, 1)[0]["value"] == 7.4


def test_audit_record_cannot_be_replaced(conn, result_id):
    db.correct_result(conn, result_id, 7.1, "ana", "Repeated measurement")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT OR REPLACE INTO audit_log"
            " (id, result_id, old_value, new_value, changed_by, reason)"
            " VALUES (1, ?, 7.4, 7.1, 'ana', 'Another reason')", (result_id,))


def test_result_can_be_corrected_repeatedly(conn, result_id):
    for value in (7.1, 7.4, 7.1):
        db.correct_result(conn, result_id, value, "ana", "Repeated measurement")
    assert db.get_results(conn, 1)[0]["value"] == 7.1
    assert len(db.get_audit_log(conn)) == 3


def test_result_and_correction_record_user_and_time(conn, result_id):
    db.correct_result(conn, result_id, 7.1, "ana", "Repeated measurement")
    result = conn.execute("SELECT * FROM results").fetchone()
    correction = db.get_audit_log(conn)[0]
    assert (result["entered_by"], correction["changed_by"]) == ("luka", "ana")
    for time in (result["entered_at"], correction["changed_at"]):
        age = datetime.now(timezone.utc).replace(tzinfo=None) - datetime.fromisoformat(time)
        assert abs(age.total_seconds()) < 60


def test_limits_match_the_ordinance(conn):
    # Typed from NN 64/2023, Annex I, not copied from database.py.
    rows = conn.execute("SELECT name, unit, min_limit, max_limit FROM parameters")
    assert {tuple(r) for r in rows} == {
        ("pH", "pH units", 6.5, 9.5),
        ("Conductivity", "uS/cm at 20 C", None, 2500),
        ("Free residual chlorine", "mg/L", None, 0.5),
        ("Nitrate", "mg/L", None, 50),
        ("Turbidity", "NTU", None, 4),
    }
