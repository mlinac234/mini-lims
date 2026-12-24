-- Mini LIMS database schema (SQLite)

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY,
    username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL                   -- never the password itself
);

CREATE TABLE IF NOT EXISTS samples (
    id           INTEGER PRIMARY KEY,
    code         TEXT NOT NULL UNIQUE,            -- lab label, e.g. W-2026-001
    location     TEXT NOT NULL,
    collected_at TEXT NOT NULL,                   -- ISO 8601: 2026-12-24T09:30
    received_by  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS parameters (
    id        INTEGER PRIMARY KEY,
    name      TEXT NOT NULL UNIQUE,
    unit      TEXT NOT NULL,
    min_limit REAL,                               -- NULL = no lower limit
    max_limit REAL                                -- NULL = no upper limit
);

CREATE TABLE IF NOT EXISTS results (
    id            INTEGER PRIMARY KEY,
    sample_id     INTEGER NOT NULL REFERENCES samples(id),
    parameter_id  INTEGER NOT NULL REFERENCES parameters(id),
    value         REAL NOT NULL,
    entered_by    TEXT NOT NULL,
    entered_at    TEXT NOT NULL DEFAULT (datetime('now')),  -- UTC
    UNIQUE (sample_id, parameter_id)
);

CREATE TABLE IF NOT EXISTS audit_log (
    id         INTEGER PRIMARY KEY,
    result_id  INTEGER NOT NULL REFERENCES results(id),
    old_value  REAL NOT NULL,
    new_value  REAL NOT NULL,
    changed_by TEXT NOT NULL,
    reason     TEXT NOT NULL CHECK (length(trim(reason)) > 0),
    changed_at TEXT NOT NULL DEFAULT (datetime('now'))      -- UTC
);

-- The audit trail is append-only: the database refuses edits and deletions.
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;

CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
