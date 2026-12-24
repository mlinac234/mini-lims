"""Web interface: connects the database and the limit check to HTML pages."""
import os
import secrets
import sqlite3

from flask import (Flask, Response, abort, flash, g, redirect,
                   render_template, request, session, url_for)
from flask_wtf import CSRFProtect
from werkzeug.security import check_password_hash

import database as db
from forms import parse_datetime, parse_value, required
from limits import evaluate
from report import build_report

SECRET_FILE = db.DATA_DIR / "secret.key"


def load_secret_key():
    """The key that signs the login cookie. Created on the first run."""
    if key := os.environ.get("SECRET_KEY"):
        return key
    if not SECRET_FILE.exists():
        SECRET_FILE.write_text(secrets.token_hex(32))
    return SECRET_FILE.read_text().strip()


def evaluated_results(conn, sample_id):
    """Results of a sample, each with its status: LOW, HIGH or OK."""
    return [
        {**r, "status": evaluate(r["value"], r["min_limit"], r["max_limit"])}
        for r in map(dict, db.get_results(conn, sample_id))
    ]


def create_app(database=db.DATABASE, config=None):
    app = Flask(__name__)
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config.update(config or {"SECRET_KEY": load_secret_key()})
    CSRFProtect(app)      # rejects forms that were not sent from our own pages

    def get_conn():
        # One connection per request, opened when it is first needed.
        if "conn" not in g:
            g.conn = db.connect(database)
        return g.conn

    @app.teardown_appcontext
    def close_conn(error):
        conn = g.pop("conn", None)
        if conn is not None:
            conn.close()

    with app.app_context():
        db.init_db(get_conn())

    # --- login ---

    @app.before_request
    def require_login():
        """Runs before every page. Without a login only two things open."""
        g.user = None
        if request.endpoint == "static":
            return None
        if "user_id" in session:
            g.user = db.get_user(get_conn(), session["user_id"])
        if g.user is None and request.endpoint != "login":
            return redirect(url_for("login"))
        return None

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            return render_template("login.html")
        user = db.get_user_by_name(get_conn(), request.form.get("username", "").strip())
        if user is None or not check_password_hash(
            user["password_hash"], request.form.get("password", "")
        ):
            return render_template(
                "login.html", error="Wrong username or password."), 401
        session.clear()
        session["user_id"] = user["id"]
        return redirect(url_for("sample_list"))

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    # --- samples ---

    @app.route("/")
    def sample_list():
        conn = get_conn()
        samples = []
        for sample in db.get_samples(conn):
            results = evaluated_results(conn, sample["id"])
            samples.append({
                **dict(sample),
                "result_count": len(results),
                "failed_count": sum(r["status"] != "OK" for r in results),
            })
        return render_template("samples.html", samples=samples)

    @app.route("/samples/new", methods=["GET", "POST"])
    def sample_new():
        if request.method == "GET":
            return render_template("sample_new.html")
        form = request.form
        try:
            sample_id = db.add_sample(
                get_conn(),
                required(form.get("code", ""), "Sample code"),
                required(form.get("location", ""), "Location"),
                parse_datetime(form.get("collected_at", "")),
                g.user["username"],
            )
        except ValueError as error:
            return render_template("sample_new.html", error=error), 400
        except sqlite3.IntegrityError:
            return render_template(
                "sample_new.html", error="This sample code already exists."), 400
        flash("Sample added.")
        return redirect(url_for("sample_detail", sample_id=sample_id))

    def sample_page(sample_id, error=None):
        conn = get_conn()
        sample = db.get_sample(conn, sample_id)
        if sample is None:
            abort(404)
        return render_template(
            "sample.html",
            sample=sample,
            results=evaluated_results(conn, sample_id),
            missing=db.get_missing_parameters(conn, sample_id),
            corrections=db.get_sample_corrections(conn, sample_id),
            error=error,
        )

    @app.get("/samples/<int:sample_id>")
    def sample_detail(sample_id):
        return sample_page(sample_id)

    @app.get("/samples/<int:sample_id>/report.pdf")
    def sample_report(sample_id):
        conn = get_conn()
        sample = db.get_sample(conn, sample_id)
        results = evaluated_results(conn, sample_id)
        if sample is None or not results:      # nothing to report
            abort(404)
        pdf = build_report(
            sample,
            results,
            db.get_sample_corrections(conn, sample_id),
            g.user["username"],
        )
        return Response(pdf, mimetype="application/pdf")

    # --- results ---

    @app.post("/samples/<int:sample_id>/results")
    def result_add(sample_id):
        if db.get_sample(get_conn(), sample_id) is None:
            abort(404)
        try:
            db.add_result(
                get_conn(),
                sample_id,
                required(request.form.get("parameter", ""), "Parameter"),
                parse_value(request.form.get("value", "")),
                g.user["username"],
            )
        except ValueError as error:
            return sample_page(sample_id, error), 400
        except sqlite3.IntegrityError:
            return sample_page(
                sample_id, "This parameter already has a result. Correct it instead."
            ), 400
        flash("Result added.")
        return redirect(url_for("sample_detail", sample_id=sample_id))

    @app.route("/results/<int:result_id>/correct", methods=["GET", "POST"])
    def result_correct(result_id):
        conn = get_conn()
        result = db.get_result(conn, result_id)
        if result is None:
            abort(404)
        if request.method == "GET":
            return render_template("correct.html", result=result)
        try:
            value = parse_value(request.form.get("value", ""))
            reason = required(request.form.get("reason", ""), "Reason")
            if value == result["value"]:
                raise ValueError("The new value is the same as the current one.")
            db.correct_result(conn, result_id, value, g.user["username"], reason)
        except ValueError as error:
            return render_template("correct.html", result=result, error=error), 400
        flash("Result corrected.")
        return redirect(url_for("sample_detail", sample_id=result["sample_id"]))

    return app


if __name__ == "__main__":
    create_app().run()
