"""
Order placement logic.

This module contains reusable, high-level functions that validate
input, log the request/response lifecycle, and delegate the actual
API call to :class:`bot.client.BinanceClient`. Keeping this logic
separate from the CLI (``cli.py``) and from the low-level client
(``bot/client.py``) keeps each layer focused and testable.
"""

from __future__ import annotations

from typing import Any

from bot.client import BinanceClient
from bot.exceptions import NetworkError, OrderExecutionError, ValidationError
from bot.logging_config import get_logger
from bot.validators import validate_order_request


def place_market_order(
    client: BinanceClient, symbol: str, side: str, quantity: float
) -> dict[str, Any]:
    """Validate and place a MARKET order.

    Args:
        client: An initialized :class:`BinanceClient` instance.
        symbol: Trading pair symbol, e.g. ``"BTCUSDT"``.
        side: Order side, ``"BUY"`` or ``"SELL"``.
        quantity: Quantity to trade.

    Returns:
        A parsed order result dictionary (see
        :meth:`BinanceClient._parse_order_response`).

    Raises:
        ValidationError: If input validation fails.
        OrderExecutionError: If the exchange rejects the order.
        NetworkError: If a network-level failure occurs.
    """
    logger = get_logger("MARKET")
    validated = validate_order_request(symbol, side, "MARKET", quantity, price=None)

    logger.info("MARKET order request: %s", validated)
    try:
        result = client.place_market_order(
            symbol=validated["symbol"],
            side=validated["side"],
            quantity=validated["quantity"],
        )
    except (OrderExecutionError, NetworkError):
        raise
    except Exception as exc:  # noqa: BLE001 - translate unexpected errors
        logger.error("Unexpected error placing MARKET order: %s", exc, exc_info=True)
        raise OrderExecutionError(f"Unexpected error placing MARKET order: {exc}") from exc

    logger.info("MARKET order result: %s", result)
    return result


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
) -> dict[str, Any]:
    """Validate and place a LIMIT order.

    Args:
        client: An initialized :class:`BinanceClient` instance.
        symbol: Trading pair symbol, e.g. ``"BTCUSDT"``.
        side: Order side, ``"BUY"`` or ``"SELL"``.
        quantity: Quantity to trade.
        price: Limit price.

    Returns:
        A parsed order result dictionary (see
        :meth:`BinanceClient._parse_order_response`).

    Raises:
        ValidationError: If input validation fails.
        OrderExecutionError: If the exchange rejects the order.
        NetworkError: If a network-level failure occurs.
    """
    logger = get_logger("LIMIT")
    validated = validate_order_request(symbol, side, "LIMIT", quantity, price=price)

    logger.info("LIMIT order request: %s", validated)
    try:
        result = client.place_limit_order(
            symbol=validated["symbol"],
            side=validated["side"],
            quantity=validated["quantity"],
            price=validated["price"],
        )
    except (OrderExecutionError, NetworkError):
        raise
    except Exception as exc:  # noqa: BLE001 - translate unexpected errors
        logger.error("Unexpected error placing LIMIT order: %s", exc, exc_info=True)
        raise OrderExecutionError(f"Unexpected error placing LIMIT order: {exc}") from exc

    logger.info("LIMIT order result: %s", result)
    return result


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
) -> dict[str, Any]:
    """Dispatch to the correct order placement function based on type.

    Args:
        client: An initialized :class:`BinanceClient` instance.
        symbol: Trading pair symbol, e.g. ``"BTCUSDT"``.
        side: Order side, ``"BUY"`` or ``"SELL"``.
        order_type: Order type, ``"MARKET"`` or ``"LIMIT"``.
        quantity: Quantity to trade.
        price: Limit price (required only when ``order_type`` is
            ``"LIMIT"``).

    Returns:
        A parsed order result dictionary.

    Raises:
        ValidationError: If input validation fails, including an
            unsupported order type.
        OrderExecutionError: If the exchange rejects the order.
        NetworkError: If a network-level failure occurs.
    """
    normalized_type = (order_type or "").strip().upper()
    if normalized_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        return place_limit_order(client, symbol, side, quantity, price)

    raise ValidationError(f"Unsupported order type: {order_type!r}")
