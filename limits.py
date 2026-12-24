"""Decides whether a result is possible and whether it is within its limits."""

# Outside these values a result is a typing error, not a bad sample.
# (lowest, highest), None = no such value
POSSIBLE = {
    "pH": (0, 14),
    "Conductivity": (0, None),
    "Free residual chlorine": (0, None),
    "Nitrate": (0, None),
    "Turbidity": (0, None),
}


def check_possible(parameter_name, value):
    """Raise ValueError if the value cannot be a real measurement."""
    lowest, highest = POSSIBLE[parameter_name]
    if evaluate(value, lowest, highest) != "OK":
        raise ValueError(f"{parameter_name} of {value:.10g} is not possible.")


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
