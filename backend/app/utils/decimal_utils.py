"""Decimal helpers: all money/quantity maths uses Decimal, never float."""
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal, InvalidOperation

CENT = Decimal("0.01")
QTY_STEP = Decimal("0.00000001")      # 8 decimal places, like most exchanges
PRICE_STEP = Decimal("0.0000000001")  # 10 decimal places (matches NUMERIC(28,10))
MAX_QUANTITY = Decimal("1000000000")


def to_decimal(value) -> Decimal:
    """Convert str/int/float to a finite Decimal. Floats go through str() to avoid binary noise."""
    if value is None or isinstance(value, bool):
        raise ValueError("not a number")
    try:
        result = Decimal(str(value).strip())
    except InvalidOperation as exc:
        raise ValueError("not a number") from exc
    if not result.is_finite():
        raise ValueError("not a finite number")
    return result


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def quantity(value: Decimal) -> Decimal:
    return value.quantize(QTY_STEP, rounding=ROUND_DOWN)


def price_precision(value: Decimal) -> Decimal:
    return value.quantize(PRICE_STEP, rounding=ROUND_HALF_UP)
