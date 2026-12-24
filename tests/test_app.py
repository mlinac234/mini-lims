from datetime import datetime, timedelta

import pytest

import database as db
from app import create_app
from conftest import CONFIG, login, make_client
from seed import SAMPLES, seed


def test_list_shows_samples_and_their_status(client):
    page = client.get("/").text
    assert "W-2026-001" in page
    assert "All 5 within limits" in page
    assert "2 of 4 out of limits" in page
    assert "No results" in page


def test_sample_page_shows_low_result(client):
    page = client.get("/samples/3").text
    assert "Storage tank B" in page
    assert ">LOW<" in page


def test_sample_page_shows_correction(client):
    page = client.get("/samples/1").text
    assert "3.2 to 0.32" in page
    assert "Typing error, decimal point" in page


def test_unknown_sample_is_404(client):
    assert client.get("/samples/999").status_code == 404


def test_empty_database_still_opens(tmp_path):
    page = make_client(tmp_path / "empty.db").get("/")
    assert page.status_code == 200
    assert "No samples yet" in page.text


def test_seed_runs_only_once(tmp_path):
    conn = db.connect(tmp_path / "seed.db")
    assert seed(conn) is True
    assert seed(conn) is False
    assert len(db.get_samples(conn)) == len(SAMPLES)
    conn.close()


def test_values_are_not_rounded(tmp_path):
    path = tmp_path / "exact.db"
    conn = db.connect(path)
    db.init_db(conn)
    sample = db.add_sample(conn, "W-1", "Tap", "2026-12-24T09:30", "luka")
    db.add_result(conn, sample, "Conductivity", 1234.567, "luka")
    conn.close()
    page = make_client(path).get(f"/samples/{sample}").text
    assert "1234.567" in page


# --- login ---

@pytest.mark.parametrize("method, url", [
    ("get", "/"),
    ("get", "/samples/1"),
    ("get", "/samples/new"),
    ("post", "/samples/1/results"),
    ("post", "/results/1/correct"),
])
def test_pages_need_login(client, method, url):
    client.post("/logout")
    response = getattr(client, method)(url)
    assert response.status_code == 302
    assert response.location == "/login"


@pytest.mark.parametrize("username, password", [
    ("ana", "wrong"),
    ("nobody", "test-password"),
])
def test_wrong_login_is_refused(client, username, password):
    client.post("/logout")
    assert login(client, username, password).status_code == 401
    assert client.get("/").status_code == 302


def test_form_without_csrf_token_is_refused(tmp_path):
    app = create_app(tmp_path / "csrf.db", {"SECRET_KEY": "test"})
    assert login(app.test_client()).status_code == 400


# --- entering data ---

def test_new_sample_records_who_received_it(client):
    page = client.post("/samples/new", follow_redirects=True, data={
        "code": "W-9", "location": "Pump room", "collected_at": "2026-12-24T12:00"}).text
    assert "W-9" in page
    assert "received by ana" in page


@pytest.mark.parametrize("field, value, message", [
    ("code", "W-2026-001", "already exists"),
    ("code", "  ", "Sample code is required"),
    ("location", "", "Location is required"),
    ("collected_at", "yesterday", "not a valid date"),
])
def test_invalid_sample_is_refused(client, field, value, message):
    data = {"code": "W-9", "location": "Tap", "collected_at": "2026-12-24T12:00"}
    response = client.post("/samples/new", data={**data, field: value})
    assert response.status_code == 400
    assert message in response.text


def test_result_accepts_decimal_comma(client):
    page = client.post("/samples/4/results", follow_redirects=True,
                       data={"parameter": "pH", "value": "9,8"}).text
    assert "9.8" in page
    assert ">HIGH<" in page


@pytest.mark.parametrize("parameter, value, message", [
    ("pH", "abc", "must be a number"),
    ("pH", "nan", "must be a number"),
    ("pH", "", "Value is required"),
    ("Gold", "1", "Unknown parameter"),
])
def test_invalid_result_is_refused(client, parameter, value, message):
    response = client.post("/samples/4/results",
                           data={"parameter": parameter, "value": value})
    assert response.status_code == 400
    assert message in response.text


def test_second_result_for_same_parameter_is_refused(client):
    response = client.post("/samples/1/results", data={"parameter": "pH", "value": "7"})
    assert response.status_code == 400
    assert "already has a result" in response.text


def test_correction_records_logged_in_user(client):
    page = client.post("/results/1/correct", follow_redirects=True,
                       data={"value": "7.6", "reason": "Repeated measurement"}).text
    assert "7.4 to 7.6" in page
    assert "<td>ana</td>" in page
    assert "Repeated measurement" in page


@pytest.mark.parametrize("value, reason, message", [
    ("7.6", " ", "Reason is required"),
    ("7.4", "No change", "same as the current one"),
])
def test_invalid_correction_changes_nothing(client, value, reason, message):
    response = client.post("/results/1/correct", data={"value": value, "reason": reason})
    assert response.status_code == 400
    assert message in response.text
    assert "7.4 to" not in client.get("/samples/1").text


# --- values that cannot be real measurements ---

@pytest.mark.parametrize("parameter, value", [
    ("pH", "74"), ("pH", "-0.1"), ("pH", "14.1"), ("Nitrate", "-5"),
    ("Conductivity", "-1"), ("Free residual chlorine", "-0.1"), ("Turbidity", "-1"),
])
def test_impossible_result_is_refused(client, parameter, value):
    response = client.post("/samples/4/results",
                           data={"parameter": parameter, "value": value})
    assert response.status_code == 400
    assert "not possible" in response.text


@pytest.mark.parametrize("parameter, value, status", [
    ("pH", "0", "LOW"), ("pH", "14", "HIGH"), ("Nitrate", "0", "OK"),
    ("Nitrate", "300", "HIGH"),
])
def test_unusual_but_possible_result_is_kept(client, parameter, value, status):
    page = client.post("/samples/4/results", follow_redirects=True,
                       data={"parameter": parameter, "value": value}).text
    assert f">{status}<" in page


def test_impossible_correction_changes_nothing(client):
    response = client.post("/results/1/correct",
                           data={"value": "74", "reason": "Typing error"})
    assert response.status_code == 400
    assert "not possible" in response.text
    assert "7.4 to" not in client.get("/samples/1").text


def test_future_collection_time_is_refused(client):
    future = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")
    response = client.post("/samples/new", data={
        "code": "W-9", "location": "Tap", "collected_at": future})
    assert response.status_code == 400
    assert "in the future" in response.text


def test_data_is_kept_after_a_restart(client, tmp_path):
    client.post("/results/1/correct", data={"value": "7.6", "reason": "Repeated"})
    app = create_app(tmp_path / "test.db", CONFIG)      # the same file as client
    restarted = app.test_client()
    login(restarted)
    assert "7.4 to 7.6" in restarted.get("/samples/1").text
