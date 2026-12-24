"""All communication with the database lives here."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from limits import check_possible

HERE = Path(__file__).parent
SCHEMA = HERE / "schema.sql"

# Where lims.db and secret.key are kept. Docker sets LIMS_DATA to its volume.
DATA_DIR = Path(os.environ.get("LIMS_DATA", HERE))
DATABASE = DATA_DIR / "lims.db"

# Limits: Croatian drinking water ordinance, NN 64/2023, Annex I.
# (name, unit, min_limit, max_limit)
PARAMETERS = [
    ("pH", "pH units", 6.5, 9.5),
    ("Conductivity", "uS/cm at 20 C", None, 2500),
    ("Free residual chlorine", "mg/L", None, 0.50),
    ("Nitrate", "mg/L", None, 50),
    ("Turbidity", "NTU", None, 4.0),
]


def connect(path=DATABASE):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row            # read columns by name
    conn.execute("PRAGMA foreign_keys = ON")  # off by default in SQLite
    return conn


@contextmanager
def transaction(conn):
    """Everything inside is saved together, or nothing is.

    Inside another transaction it joins the outer one.
    """
    if conn.in_transaction:
        yield
        return
    with conn:                                # commits, or rolls back on error
        conn.execute("BEGIN IMMEDIATE")
        yield


def init_db(conn):
    """Create the tables and load the parameters. Safe to run repeatedly."""
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO parameters (name, unit, min_limit, max_limit)"
            " VALUES (?, ?, ?, ?)",
            PARAMETERS,
        )


def add_user(conn, username, password_hash):
    with transaction(conn):
        cur = conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
    return cur.lastrowid


def get_user(conn, user_id):
    return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_user_by_name(conn, username):
    return conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()


def add_sample(conn, code, location, collected_at, received_by):
    with transaction(conn):
        cur = conn.execute(
            "INSERT INTO samples (code, location, collected_at, received_by)"
            " VALUES (?, ?, ?, ?)",
            (code, location, collected_at, received_by),
        )
    return cur.lastrowid


def add_result(conn, sample_id, parameter_name, value, entered_by):
    row = conn.execute(
        "SELECT id FROM parameters WHERE name = ?", (parameter_name,)
    ).fetchone()
    if row is None:
        raise ValueError(f"Unknown parameter: {parameter_name}")
    check_possible(parameter_name, value)
    with transaction(conn):
        cur = conn.execute(
            "INSERT INTO results (sample_id, parameter_id, value, entered_by)"
            " VALUES (?, ?, ?, ?)",
            (sample_id, row["id"], value, entered_by),
        )
    return cur.lastrowid


def correct_result(conn, result_id, new_value, changed_by, reason):
    """Change a result and record the change. Both happen, or neither does."""
    with transaction(conn):
        row = conn.execute(
            "SELECT r.value, p.name FROM results r"
            " JOIN parameters p ON p.id = r.parameter_id WHERE r.id = ?",
            (result_id,),
        ).fetchone()
        if row is None:
            raise ValueError(f"Unknown result: {result_id}")
        check_possible(row["name"], new_value)
        # The audit record comes first: a trigger refuses the change without it.
        conn.execute(
            "INSERT INTO audit_log"
            " (result_id, old_value, new_value, changed_by, reason)"
            " VALUES (?, ?, ?, ?, ?)",
            (result_id, row["value"], new_value, changed_by, reason),
        )
        conn.execute(
            "UPDATE results SET value = ? WHERE id = ?", (new_value, result_id)
        )


def get_result(conn, result_id):
    """One result with its parameter and sample, or None."""
    return conn.execute(
        "SELECT r.id, r.sample_id, r.value, p.name, p.unit, s.code"
        " FROM results r JOIN parameters p ON p.id = r.parameter_id"
        " JOIN samples s ON s.id = r.sample_id WHERE r.id = ?",
        (result_id,),
    ).fetchone()


def get_missing_parameters(conn, sample_id):
    """Parameters that have no result yet for this sample."""
    return conn.execute(
        "SELECT * FROM parameters WHERE id NOT IN"
        " (SELECT parameter_id FROM results WHERE sample_id = ?) ORDER BY id",
        (sample_id,),
    ).fetchall()


def get_results(conn, sample_id):
    return conn.execute(
        "SELECT r.id, p.name, r.value, p.unit, p.min_limit, p.max_limit"
        " FROM results r JOIN parameters p ON p.id = r.parameter_id"
        " WHERE r.sample_id = ? ORDER BY p.id",
        (sample_id,),
    ).fetchall()


def get_audit_log(conn):
    return conn.execute("SELECT * FROM audit_log ORDER BY id").fetchall()


def get_samples(conn):
    """All samples, newest first."""
    return conn.execute(
        "SELECT * FROM samples ORDER BY collected_at DESC, id DESC"
    ).fetchall()


def get_sample(conn, sample_id):
    """One sample, or None if it does not exist."""
    return conn.execute(
        "SELECT * FROM samples WHERE id = ?", (sample_id,)
    ).fetchone()


def get_sample_corrections(conn, sample_id):
    """Audit trail of one sample, newest first."""
    return conn.execute(
        "SELECT a.*, p.name FROM audit_log a"
        " JOIN results r ON r.id = a.result_id"
        " JOIN parameters p ON p.id = r.parameter_id"
        " WHERE r.sample_id = ? ORDER BY a.id DESC",
        (sample_id,),
    ).fetchall()
