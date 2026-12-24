"""Shows the database at work. Uses made-up results, stored only in memory."""
from database import (add_result, add_sample, connect, correct_result,
                      get_audit_log, get_results, init_db)
from limits import evaluate


def print_results(conn, sample_id):
    for r in get_results(conn, sample_id):
        try:
            status = evaluate(r["value"], r["min_limit"], r["max_limit"])
        except NotImplementedError:
            status = "? (evaluate is not written yet)"
        print(f"  {r['name']:<24}{r['value']:>8} {r['unit']:<16}{status}")


conn = connect(":memory:")
init_db(conn)

sample = add_sample(conn, "W-2026-001", "Tap, lab 1", "2026-12-24T09:30", "luka")
add_result(conn, sample, "pH", 7.4, "luka")
chlorine = add_result(conn, sample, "Free residual chlorine", 3.2, "luka")
add_result(conn, sample, "Nitrate", 12.5, "luka")

print("Sample W-2026-001")
print_results(conn, sample)

correct_result(conn, chlorine, 0.32, "luka", "Typing error, decimal point")
print("\nAfter the correction")
print_results(conn, sample)

print("\nAudit trail")
for a in get_audit_log(conn):
    print(f"  {a['changed_at']} UTC  {a['changed_by']}: "
          f"{a['old_value']} -> {a['new_value']}  ({a['reason']})")
