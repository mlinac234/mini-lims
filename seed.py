"""Fills lims.db with made-up samples, so that the pages have data to show."""
from database import (DATABASE, add_result, add_sample, connect, correct_result,
                      get_samples, init_db, transaction)

SAMPLES = [
    ("W-2026-001", "Tap, lab 1", "2026-12-21T09:30", {
        "pH": 7.4, "Conductivity": 412, "Free residual chlorine": 3.2,
        "Nitrate": 12.5, "Turbidity": 0.4}),
    ("W-2026-002", "Well, north field", "2026-12-22T10:15", {
        "pH": 7.1, "Conductivity": 890, "Nitrate": 63, "Turbidity": 5.2}),
    ("W-2026-003", "Storage tank B", "2026-12-23T08:45", {
        "pH": 6.2, "Conductivity": 530, "Free residual chlorine": 0.18}),
    ("W-2026-004", "Tap, canteen", "2026-12-24T11:00", {}),
    ("W-2026-005", "Tap, lab 5", "2026-12-23T09:30", {
        "pH": 9.4, "Conductivity": 412,
        "Nitrate": 10.5, "Turbidity": 0.4}),

]


def seed(conn):
    """Add the samples. Does nothing if there are samples already."""
    init_db(conn)
    if get_samples(conn):
        return False
    with transaction(conn):      # all samples, or none
        result_ids = {}
        for code, location, collected_at, results in SAMPLES:
            sample_id = add_sample(conn, code, location, collected_at, "luka")
            for name, value in results.items():
                result_ids[code, name] = add_result(conn, sample_id, name, value, "luka")
        correct_result(conn, result_ids["W-2026-001", "Free residual chlorine"],
                       0.32, "luka", "Typing error, decimal point")
    return True


if __name__ == "__main__":
    conn = connect(DATABASE)
    print("Samples added." if seed(conn) else "lims.db already has samples.")
    conn.close()
