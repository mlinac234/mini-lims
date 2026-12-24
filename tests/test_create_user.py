import pytest
from werkzeug.security import check_password_hash

import create_user
import database as db


@pytest.fixture
def run(tmp_path, monkeypatch):
    """Runs create_user.py with typed answers, on a temporary database."""
    path = tmp_path / "users.db"

    def run(password, repeated):
        answers = iter([password, repeated])
        monkeypatch.setattr("builtins.input", lambda _: "ana")
        monkeypatch.setattr(create_user, "getpass", lambda _: next(answers))
        monkeypatch.setattr(create_user, "connect", lambda: db.connect(path))
        create_user.main()
        conn = db.connect(path)
        user = db.get_user_by_name(conn, "ana")
        conn.close()
        return user

    return run


def test_password_is_stored_only_as_hash(run):
    user = run("long-password", "long-password")
    assert "long-password" not in tuple(user)
    assert check_password_hash(user["password_hash"], "long-password")


@pytest.mark.parametrize("password, repeated", [
    ("short", "short"),
    ("long-password", "another-password"),
])
def test_bad_password_is_refused(run, password, repeated):
    with pytest.raises(SystemExit):
        run(password, repeated)
