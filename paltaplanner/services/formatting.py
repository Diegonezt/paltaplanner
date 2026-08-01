from __future__ import annotations

from decimal import Decimal, InvalidOperation


def money(value: float | int | str) -> str:
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        amount = Decimal("0")

    sign = "-" if amount < 0 else ""
    amount = abs(amount)
    whole, cents = f"{amount:.2f}".split(".")
    groups: list[str] = []
    while whole:
        groups.append(whole[-3:])
        whole = whole[:-3]
    grouped = ".".join(reversed(groups)) or "0"
    return f"{sign}${grouped},{cents}"
