"""Shared by all tests. pytest finds the client fixture here by itself."""
import pytest
from werkzeug.security import generate_password_hash

import database as db
from app import create_app
from seed import seed

CONFIG = {"SECRET_KEY": "test", "WTF_CSRF_ENABLED": False}


def login(client, username="ana", password="test-password"):
    return client.post("/login", data={"username": username, "password": password})


def make_client(path):
    """A client with one user, already logged in."""
    app = create_app(path, CONFIG)
    conn = db.connect(path)
    db.add_user(conn, "ana", generate_password_hash("test-password"))
    conn.close()
    client = app.test_client()
    login(client)
    return client


@pytest.fixture
def client(tmp_path):
    path = tmp_path / "test.db"          # a temporary file, never lims.db
    conn = db.connect(path)
    seed(conn)
    conn.close()
    return make_client(path)
