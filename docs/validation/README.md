# Validation plan

Validation documentation for Mini LIMS, modelled on the risk-based approach of
GAMP 5 (second edition).

This is a learning exercise. The author of the software also wrote and ran the
validation, so there is no independent review or quality unit approval. It does
not make Mini LIMS suitable for real laboratory decisions.

## System

| | |
|---|---|
| System | Mini LIMS, a web application for drinking water samples |
| Version | Commit to be fixed before the tests are run |
| Intended use | Record samples and results, compare results with limits, keep a history of corrections, create a PDF report |
| Software category | 5, custom application |
| Environment | Docker container, Python 3.12, SQLite |

**Out of scope:** laboratory instruments, sampling, the host computer, and the
internal quality of the libraries used (Flask, fpdf2, SQLite, waitress).

## Documents

| Document | Question it answers | Status |
|---|---|---|
| [Requirements](requirements.md) | What must the system do? | In progress |
| Risk analysis | What can go wrong, and how serious is it? | Not started |
| Tests and traceability | Is there evidence for every requirement? | Not started |
| Validation report | What was found, and is the system fit for its intended use? | Not started |

## Approach

1. Every requirement gets an ID that never changes and is never reused.
2. Every requirement is assessed for risk. Higher risk means more testing.
3. Every requirement is linked to at least one test, automated or manual.
4. A requirement that is not met is recorded as a deviation. It is then fixed
   and tested again, or accepted with a written reason.
5. The report summarises the results and open deviations and gives a conclusion.
