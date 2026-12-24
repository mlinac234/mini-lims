# Tests and traceability

Every requirement and the evidence for it. The tests are in [`tests/`](../../tests)
and run on every change. `tests/test_traceability.py` checks that no requirement is
missing here and that every named test exists.

## Traceability

| Requirement | Risk | Evidence | Result |
|---|---|---|---|
| URS-01 | R-01 | `test_pages_need_login`, `test_report_needs_login`, `test_form_without_csrf_token_is_refused` | Pass |
| URS-02 | R-01 | `test_wrong_login_is_refused`, `test_password_is_stored_only_as_hash`, `test_bad_password_is_refused` | Pass |
| URS-03 | R-02, R-03 | `test_new_sample_records_who_received_it`, `test_invalid_sample_is_refused`, `test_future_collection_time_is_refused` | Pass after DEV-03 |
| URS-04 | R-02 | `test_invalid_sample_is_refused` | Pass |
| URS-05 | R-07 | `test_result_and_correction_record_user_and_time`, `test_result_needs_existing_sample`, `test_second_result_for_same_parameter_is_refused` | Pass |
| URS-06 | R-04 | `test_invalid_result_is_refused`, `test_impossible_result_is_refused`, `test_impossible_correction_changes_nothing`, `test_unusual_but_possible_result_is_kept` | Pass after DEV-02 |
| URS-07 | R-05 | `test_evaluate`, `test_sample_page_shows_low_result`, `test_result_accepts_decimal_comma` | Pass |
| URS-08 | R-06 | `test_limits_match_the_ordinance`, check M-01 | Pass |
| URS-09 | R-08 | `test_correction_is_logged`, `test_correction_records_logged_in_user`, `test_correction_without_reason_changes_nothing`, `test_invalid_correction_changes_nothing` | Pass |
| URS-10 | R-08, R-09 | `test_result_cannot_change_without_audit_record`, `test_audit_log_is_append_only`, `test_audit_record_cannot_be_replaced`, `test_result_can_be_corrected_repeatedly` | Pass after DEV-01 |
| URS-11 | R-10 | `test_report_shows_all_data_of_a_sample`, `test_report_shows_results_and_correction`, `test_report_names_parameters_out_of_limits`, `test_croatian_letters` | Pass |
| URS-12 | R-11 | `test_data_is_kept_after_a_restart`, check M-02 | Pass |

R-12 has no requirement and no test. It is a remaining risk in the [report](report.md).

## Checks outside pytest

**M-01, limits compared with the ordinance (24 December 2026).** The limits in the
system were compared with [NN 64/2023](https://narodne-novine.nn.hr/clanci/sluzbeni/2023_06_64_1057.html),
Annex I. The correction [NN 88/2023](https://narodne-novine.nn.hr/clanci/sluzbeni/2023_07_88_1384.html)
does not change any of them.

| Parameter | Ordinance | System |
|---|---|---|
| pH | 6.5 to 9.5 | 6.5 to 9.5 |
| Conductivity at 20 °C | 2500 µS/cm | max 2500 |
| Free residual chlorine | 0.50 mg/L | max 0.5 |
| Nitrate | 50 mg/L | max 50 |
| Turbidity | 4.0 NTU | max 4 |

**M-02, container replaced.** GitHub Actions adds samples, replaces the Docker
container and checks that the samples are still there. It runs on every change.

## Test runs

| Run | Version | Environment | Result |
|---|---|---|---|
| [1](https://github.com/mlinac234/mini-lims/actions/runs/51645195588) | `f29f793`, before the fixes | GitHub Actions, Python 3.12 | 73 passed, **14 failed** |
| [2](https://github.com/mlinac234/mini-lims/actions/runs/51645266835) | `bbbe6e9`, after the fixes | GitHub Actions, Python 3.12 | 87 passed, M-02 passed |
