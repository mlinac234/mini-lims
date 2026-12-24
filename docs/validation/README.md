# Validation plan

Validation documentation for Mini LIMS, modelled on the risk-based approach of
GAMP 5 (second edition).

This is a learning exercise. The documents and tests were prepared with an AI
assistant. There was no independent review or quality unit approval, so Mini
LIMS is still not suitable for real laboratory decisions.

**Author's review:** Luka Mlinac, 24 December 2026, no changes requested.

## System

| | |
|---|---|
| System | Mini LIMS, a web application for drinking water samples |
| Version tested | [`bbbe6e9`](https://github.com/mlinac234/mini-lims/commit/bbbe6e9fa19f35e2f1b834397fd7ffb649fe83df) |
| Intended use | Record samples and results, compare results with limits, keep a history of corrections, create a PDF report |
| Software category | 5, custom application |
| Environment | Docker container, Python 3.12, SQLite |

**Out of scope:** laboratory instruments, sampling, the host computer, and the
internal quality of the libraries used (Flask, fpdf2, SQLite, waitress).

## Documents

| Document | Question it answers |
|---|---|
| [Requirements](requirements.md) | What must the system do? |
| [Risk analysis](risk-analysis.md) | What can go wrong, and how serious is it? |
| [Tests and traceability](tests.md) | Is there evidence for every requirement? |
| [Validation report](report.md) | What was found, and is the system fit for its intended use? |

## Approach

1. Every requirement gets an ID that never changes and is never reused.
2. Every requirement is assessed for risk. Higher risk means more testing.
3. Every requirement is linked to at least one test, automated or manual.
4. A requirement that is not met is recorded as a deviation. It is then fixed
   and tested again, or accepted with a written reason.
5. The report summarises the results and open risks and gives a conclusion.

**Acceptance criteria:** every requirement has a passed test, and no deviation
with high priority is open.
