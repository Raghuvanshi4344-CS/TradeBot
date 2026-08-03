"""
Input validation utilities for the trading bot CLI.

All functions here raise :class:`bot.exceptions.ValidationError` with a
meaningful message when validation fails, and otherwise return the
normalized (e.g. upper-cased/stripped) value.
"""

from __future__ import annotations

from bot.exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def validate_symbol(symbol: str) -> str:
    """Validate a trading symbol.

    Args:
        symbol: The trading pair symbol, e.g. ``"BTCUSDT"``.

    Returns:
        The normalized (upper-cased, stripped) symbol.

    Raises:
        ValidationError: If the symbol is empty or not a string.
    """
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValidationError("Symbol must not be empty.")
    return symbol.strip().upper()


def validate_side(side: str) -> str:
    """Validate an order side.

    Args:
        side: The order side, expected to be ``"BUY"`` or ``"SELL"``.

    Returns:
        The normalized (upper-cased) side.

    Raises:
        ValidationError: If the side is not ``BUY`` or ``SELL``.
    """
    if not isinstance(side, str) or side.strip().upper() not in VALID_SIDES:
        raise ValidationError(
            f"Side must be one of {sorted(VALID_SIDES)}, got: {side!r}"
        )
    return side.strip().upper()


def validate_order_type(order_type: str) -> str:
    """Validate an order type.

    Args:
        order_type: The order type, expected to be ``"MARKET"`` or
            ``"LIMIT"``.

    Returns:
        The normalized (upper-cased) order type.

    Raises:
        ValidationError: If the order type is not ``MARKET`` or ``LIMIT``.
    """
    if (
        not isinstance(order_type, str)
        or order_type.strip().upper() not in VALID_ORDER_TYPES
    ):
        raise ValidationError(
            f"Order type must be one of {sorted(VALID_ORDER_TYPES)}, "
            f"got: {order_type!r}"
        )
    return order_type.strip().upper()


def validate_quantity(quantity: float) -> float:
    """Validate an order quantity.

    Args:
        quantity: The quantity to trade. Must be strictly positive.

    Returns:
        The quantity as a float.

    Raises:
        ValidationError: If the quantity is not a positive number.
    """
    try:
        quantity_value = float(quantity)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"Quantity must be a number, got: {quantity!r}") from exc

    if quantity_value <= 0:
        raise ValidationError(f"Quantity must be > 0, got: {quantity_value}")
    return quantity_value


def validate_price(price: float | None, order_type: str) -> float | None:
    """Validate an order price.

    Args:
        price: The limit price, or ``None`` for MARKET orders.
        order_type: The normalized order type (``"MARKET"`` or ``"LIMIT"``).

    Returns:
        The price as a float for LIMIT orders, or ``None`` for MARKET
        orders.

    Raises:
        ValidationError: If the order type is LIMIT and the price is
            missing or not a positive number.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValidationError("Price is required for LIMIT orders.")

    try:
        price_value = float(price)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"Price must be a number, got: {price!r}") from exc

    if price_value <= 0:
        raise ValidationError(f"Price must be > 0, got: {price_value}")
    return price_value


def validate_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
) -> dict[str, object]:
    """Validate a full order request in one call.

    Args:
        symbol: Trading pair symbol, e.g. ``"BTCUSDT"``.
        side: Order side, ``"BUY"`` or ``"SELL"``.
        order_type: Order type, ``"MARKET"`` or ``"LIMIT"``.
        quantity: Quantity to trade.
        price: Limit price (required only for LIMIT orders).

    Returns:
        A dictionary with normalized and validated fields:
        ``symbol``, ``side``, ``order_type``, ``quantity``, ``price``.

    Raises:
        ValidationError: If any field fails validation.
    """
    normalized_symbol = validate_symbol(symbol)
    normalized_side = validate_side(side)
    normalized_type = validate_order_type(order_type)
    normalized_quantity = validate_quantity(quantity)
    normalized_price = validate_price(price, normalized_type)

    return {
        "symbol": normalized_symbol,
        "side": normalized_side,
        "order_type": normalized_type,
        "quantity": normalized_quantity,
        "price": normalized_price,
    }
