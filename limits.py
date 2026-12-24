"""Decides whether a result is within its limits."""


def evaluate(value, min_limit, max_limit):
    """Return "LOW", "HIGH" or "OK".

    A limit of None means that there is no limit on that side.
    A value exactly on a limit is still OK.
    """
    if min_limit is not None and value < min_limit:
        return "LOW"
    if max_limit is not None and value > max_limit:
        return "HIGH"
    return "OK"
