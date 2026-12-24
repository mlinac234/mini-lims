import pytest

from limits import evaluate


@pytest.mark.parametrize("value, low, high, expected", [
    (7.4, 6.5, 9.5, "OK"),
    (6.4, 6.5, 9.5, "LOW"),
    (9.6, 6.5, 9.5, "HIGH"),
    (6.5, 6.5, 9.5, "OK"),      # exactly on the lower limit
    (9.5, 6.5, 9.5, "OK"),      # exactly on the upper limit
    (12.5, None, 50, "OK"),     # no lower limit
    (51, None, 50, "HIGH"),
    (0.1, 0.2, None, "LOW"),    # no upper limit
    (-1, 0, 10, "LOW"),         # a limit of 0 is a real limit
])
def test_evaluate(value, low, high, expected):
    assert evaluate(value, low, high) == expected
