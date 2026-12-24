import sqlite3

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
