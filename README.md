# Mini LIMS

[![tests](https://github.com/mlinac234/mini-lims/actions/workflows/tests.yml/badge.svg)](https://github.com/mlinac234/mini-lims/actions/workflows/tests.yml)

A small laboratory information management system (LIMS) for drinking water
samples. It stores samples and results, flags values outside the legal limits,
records every correction in an audit trail and creates a PDF report.

![List of samples](docs/samples.png)

![Sample with results out of limits](docs/sample.png)

## Features

- **Samples and results:** entered through web forms, by logged-in users only.
- **Input check:** impossible values, such as a pH of 74, are refused.
- **Limit check:** every result is shown as `OK`, `LOW` or `HIGH`. The limits come
  from the Croatian drinking water ordinance (NN 64/2023, Annex I).
- **Audit trail:** a correction needs a reason and keeps the old value, the new
  value, the user and the time. Database triggers block editing or deleting
  audit records, and any change of a result without one.
- **PDF report:** results, limits, conclusion and corrections of one sample.

## Run with Docker

```
docker compose up --build --detach
docker compose exec web python create_user.py
docker compose exec web python seed.py
```

Then open http://127.0.0.1:8000. The last command adds made-up example samples
and is optional. The data is kept in a Docker volume.

## Run with Python 3.12

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python create_user.py
python seed.py
python app.py
```

On Linux or macOS, activate with `source .venv/bin/activate`.
Then open http://127.0.0.1:5000. Run the tests with `python -m pytest`.

## How it is built

| File | Purpose |
|---|---|
| `schema.sql` | tables and audit trail triggers |
| `database.py` | all SQL queries and transactions |
| `limits.py` | the limit check |
| `forms.py` | validation of user input |
| `report.py` | PDF report |
| `app.py` | pages and login |
| `tests/` | automated tests (pytest) |

Python, Flask, SQLite, fpdf2, Docker and GitHub Actions.

Design decisions:

- The status of a result is calculated when it is shown, not stored, so it
  cannot become outdated after a correction.
- A correction and its audit record are saved in one transaction: both or neither.
- The user name in the audit trail comes from the login, not from the form.
- Passwords are stored only as hashes, and forms are protected against CSRF.

## Validation exercise

[`docs/validation`](docs/validation/README.md) contains requirements, a risk
analysis, tests linked to every requirement and a report, modelled on GAMP 5.
The work found three deviations, which were fixed and tested again.

## Limitations

This is a learning project, not a system approved for laboratory use, and it must
not be used for real laboratory decisions. All example data is made up. All users have the same
rights, limits cannot be edited in the interface, and it runs without HTTPS.

## License of the fonts

The DejaVu fonts in `fonts/` are included under their own
[license](fonts/LICENSE.txt).
