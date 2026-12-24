# Validation report

## Summary

All 12 requirements have a passed test in version `bbbe6e9`. The first test run
found three deviations. All three were fixed and tested again, and none is open.
Details are in [Tests and traceability](tests.md).

## Deviations

### DEV-01: results could change without a correction record

- **Requirement:** URS-10. **Priority:** high.
- **Found:** a result could be changed or deleted directly in the database, and
  a correction record could be overwritten with `INSERT OR REPLACE`.
- **Cause:** only changing and deleting correction records was blocked. The
  results themselves were not protected.
- **Fix:** new database triggers. A value can change only if the newest
  correction record describes exactly that change.
- **Retest:** passed.

### DEV-02: impossible values were accepted

- **Requirement:** URS-06. **Priority:** high.
- **Found:** pH 74 was stored, and nitrate of -5 mg/L was stored and marked OK.
- **Cause:** the program checked only that the value was a number.
- **Fix:** each parameter has a range of possible values, checked for new
  results and for corrections.
- **Retest:** passed.

### DEV-03: collection time in the future was accepted

- **Requirement:** URS-03. **Priority:** medium.
- **Found:** a sample collected in 2099 could be saved.
- **Cause:** only the format of the date was checked.
- **Fix:** a time more than one day ahead is refused. The one-day tolerance is
  needed because the container clock runs in UTC.
- **Retest:** passed.

## Remaining risks

| Risk | Why it remains |
|---|---|
| No backup. A failed disk means lost data (R-12). | Must be solved before any real use. |
| A person with write access to the database file can remove the triggers. | The program cannot prevent this. Access to the computer must be restricted. |
| All users have the same rights, and failed logins are not limited. | The system is reachable only from the computer it runs on. |
| Changing a limit in the code does not update an existing database. A changed limit would also change the status of old results. | The limits have not changed yet. Limits need a validity date before the first change. |
| The user who entered a result is stored but not shown on the page or in the report. | The information is in the database. |
| Sample data cannot be corrected after saving. | Outside the current requirements. |

## Conclusion

The acceptance criteria in the [plan](README.md) are met. Mini LIMS does what its
requirements describe **as a demonstration system with made-up data**.

It is not released for real laboratory use. That would need at least a backup,
user roles, HTTPS, and a review by someone who did not develop the system.
