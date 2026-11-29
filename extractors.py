from config import (
    budget_pattern,
    skiss_pattern,
)


def extract_budget(description):

    if not description:
        return None

    match = budget_pattern.search(description)

    if not match:
        return None

    return int(match.group(1).replace(" ", ""))


def extract_skissuppdrag(description):

    if not description:
        return None

    match = skiss_pattern.search(description)

    if not match:
        return None

    count = int(match.group(1)) if match.group(1) else 1

    fee = int(match.group(2).replace(" ", ""))

    return count, fee
