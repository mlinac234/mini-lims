from io import BytesIO

import pytest
from pypdf import PdfReader

from report import build_report, limits_text


def read_text(pdf_bytes):
    text = " ".join(p.extract_text() for p in PdfReader(BytesIO(pdf_bytes)).pages)
    return " ".join(text.split())


@pytest.mark.parametrize("low, high, expected", [
    (6.5, 9.5, "6.5 to 9.5"),
    (None, 50, "max 50"),
    (0, None, "min 0"),
    (None, None, "none"),
])
def test_limits_text(low, high, expected):
    assert limits_text(low, high) == expected


def test_report_shows_results_and_correction(client):
    response = client.get("/samples/1/report.pdf")
    assert response.mimetype == "application/pdf"
    text = read_text(response.data)
    assert "Test report W-2026-001" in text
    assert "All tested parameters (5) are within limits." in text
    assert "3.2 to 0.32" in text
    assert "by ana" in text


def test_report_names_parameters_out_of_limits(client):
    text = read_text(client.get("/samples/2/report.pdf").data)
    assert "2 of 4 results out of limits: Nitrate, Turbidity." in text


@pytest.mark.parametrize("sample_id", [4, 999])
def test_no_report_without_results(client, sample_id):
    assert client.get(f"/samples/{sample_id}/report.pdf").status_code == 404


def test_report_needs_login(client):
    client.post("/logout")
    assert client.get("/samples/1/report.pdf").status_code == 302


def test_croatian_letters():
    sample = {"code": "W-1", "location": "Sušak, Đure Šporera čćž",
              "collected_at": "2026-12-24T09:30", "received_by": "luka"}
    result = {"name": "pH", "value": 7.4, "unit": "pH units",
              "min_limit": 6.5, "max_limit": 9.5, "status": "OK"}
    assert sample["location"] in read_text(build_report(sample, [result], [], "luka"))


def test_report_shows_all_data_of_a_sample(client):
    text = read_text(client.get("/samples/3/report.pdf").data)
    for expected in ("Location: Storage tank B", "Collected: 2026-12-23 08:45",
                     "Received by: luka", "pH 6.2 pH units 6.5 to 9.5 LOW",
                     "NN 64/2023"):
        assert expected in text
