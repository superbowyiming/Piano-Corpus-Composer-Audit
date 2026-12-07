"""Rounding used for the numbers in results/ (tables and figure labels) and in the supervisor summary (2026-12-03, v18).

Round half up, from an exact value: Fraction, int, Decimal or the text of a decimal number. A float is refused, because its
binary value is not the decimal value it stands for (2.675 is stored as 2.67499...). The fraction is written as a Decimal with
60 digits and rounded with ROUND_HALF_UP; a fraction with a denominator below 10**12 that is not exactly halfway is at least
10**-16 or so away from halfway, so 60 digits decide it correctly.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, localcontext
from fractions import Fraction


def half_up(x, places: int, commas: bool = False) -> str:
    """x rounded half up to the given number of decimals, as text."""
    if isinstance(x, float):
        raise TypeError(f"half_up needs an exact value (Fraction, int, Decimal or text), not a float: {x!r}")
    q = Fraction(x)
    with localcontext() as ctx:
        ctx.prec = 60
        d = (Decimal(q.numerator) / Decimal(q.denominator)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return f"{d:,f}" if commas else f"{d:f}"


def percent(a, b, places: int = 2) -> str:
    """100 * a / b rounded half up."""
    return half_up(Fraction(a) / Fraction(b) * 100, places)


if __name__ == "__main__":
    tests = [(Fraction("360.25"), 1, "360.3"), (Fraction(1, 8), 2, "0.13"), (Fraction(5, 2), 0, "3"), ("2.675", 2, "2.68"),
             (Fraction(31, 130) * 100, 1, "23.8"), (Fraction(1, 3), 2, "0.33"), (0, 2, "0.00"), (Fraction("1234.5"), 0, "1235")]
    for x, p, want in tests:
        assert half_up(x, p) == want, (x, p, half_up(x, p), want)
    assert percent(1, 8) == "12.50" and half_up(Fraction("12345.5"), 0, commas=True) == "12,346"
    print(len(tests) + 2, "tests passed")
