# Risk analysis

The ratings are the author's estimates for the system **before** the controls in
the last column. They decide how thoroughly each requirement is tested.

## Method

| Rating | Severity | Probability | Detectability |
|---|---|---|---|
| High | Wrong decision about water safety, or lost evidence | Expected in normal work | Noticed almost at once |
| Medium | Extra work or repeated sampling | Happens occasionally | Noticed only by a careful check |
| Low | Inconvenience | Rare | Probably not noticed |

Low detectability makes a risk worse, because nobody notices the error.

**Step 1: severity and probability give the risk class.**

| Severity | Low probability | Medium probability | High probability |
|---|---|---|---|
| High | 2 | 1 | 1 |
| Medium | 3 | 2 | 1 |
| Low | 3 | 3 | 2 |

**Step 2: risk class and detectability give the priority.**

| Risk class | Low detectability | Medium detectability | High detectability |
|---|---|---|---|
| 1 | High | High | Medium |
| 2 | High | Medium | Low |
| 3 | Medium | Low | Low |

**Testing:** high priority needs tests of normal use, invalid input and boundary
values or attempts to bypass the control, where they apply. Medium and low
priority need at least a test of normal use.

## Risks

| ID | Risk | Requirement | Severity | Probability | Detectability | Priority | Control |
|---|---|---|---|---|---|---|---|
| R-01 | Someone without a login reads or changes data | URS-01, URS-02 | High | Medium | Medium | **High** | Login on every page, hashed passwords, protection against forged forms |
| R-02 | Two samples are mixed up | URS-03, URS-04 | High | Medium | Medium | **High** | Required fields, unique sample code |
| R-03 | The collection time is wrong | URS-03 | Medium | Medium | Medium | **Medium** | Invalid and future times are refused |
| R-04 | A typing error is stored as a result | URS-06 | High | High | Medium | **High** | Impossible values are refused; possible errors can be corrected |
| R-05 | A result gets the wrong status, for example exactly on a limit | URS-07 | High | Low | Low | **High** | Status is calculated in one function, tested on the limits |
| R-06 | A limit in the system differs from the ordinance | URS-08 | High | Low | Low | **High** | Limits checked against the official text |
| R-07 | It is not known who entered a result, or when | URS-05 | Medium | Low | Medium | **Low** | User comes from the login, time from the system |
| R-08 | A result is changed or deleted without a trace | URS-09, URS-10 | High | Low | Low | **High** | The database refuses a change without a correction record |
| R-09 | The correction history is altered | URS-10 | High | Low | Low | **High** | The database refuses to change, delete or replace a record |
| R-10 | The PDF report is incomplete or differs from the stored data | URS-11 | High | Low | Medium | **Medium** | Report is created from the database on every request |
| R-11 | Data is lost at a restart or an update | URS-12 | High | Low | High | **Low** | Data is kept in a volume outside the container |
| R-12 | Data is lost because the disk fails | none | High | Medium | High | **Medium** | None. See the remaining risks in the report |
