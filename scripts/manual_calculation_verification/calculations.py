from decimal import Decimal, getcontext


getcontext().prec = 28
ZERO = Decimal("0")
MATCH_LIMIT = Decimal("0.01")
MINOR_LIMIT = Decimal("0.02")


def dec(value):
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def weighted_average(items):
    numerator = ZERO
    denominator = ZERO
    details = []
    for item in items:
        value = dec(item["value"])
        weight = dec(item["weight"])
        if value is None or weight is None or weight <= ZERO:
            continue
        contribution = value * weight
        numerator += contribution
        denominator += weight
        details.append({**item, "weight": weight, "contribution": contribution})
    if denominator <= ZERO:
        return None, ZERO, ZERO, details
    return numerator / denominator, numerator, denominator, details


def classify_difference(manual, system):
    if manual is None or system is None:
        return "NOT COMPARABLE", None
    difference = abs(manual - system)
    if difference <= MATCH_LIMIT:
        status = "MATCH"
    elif difference <= MINOR_LIMIT:
        status = "MINOR DIFFERENCE"
    else:
        status = "MISMATCH"
    return status, difference
