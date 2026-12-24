"""Creates a user who can log in. Run it in a terminal."""
import sqlite3
from getpass import getpass

from werkzeug.security import generate_password_hash

from database import add_user, connect, init_db
from forms import parse_username

MIN_LENGTH = 8


def main():
    try:
        username = parse_username(input("Username: "))
    except ValueError as error:
        raise SystemExit(error)
    password = getpass("Password (not shown while you type): ")
    if len(password) < MIN_LENGTH:
        raise SystemExit(f"Password needs at least {MIN_LENGTH} characters.")
    if password != getpass("Repeat password: "):
        raise SystemExit("Passwords do not match.")

    conn = connect()
    init_db(conn)
    try:
        add_user(conn, username, generate_password_hash(password))
    except sqlite3.IntegrityError:
        raise SystemExit(f"User {username} already exists.")
    finally:
        conn.close()
    print(f"User {username} created.")


if __name__ == "__main__":
    main()
