"""
Custom exception hierarchy for the trading bot.

Using dedicated exception types (instead of bare ``Exception`` or
built-in types) makes error handling in ``cli.py`` precise and
predictable, and produces clearer log messages.
"""

from __future__ import annotations


class TradingBotError(Exception):
    """Base class for all trading bot exceptions."""


class ValidationError(TradingBotError):
    """Raised when CLI input fails validation.

    Examples include an empty symbol, an invalid side/order type,
    a non-positive quantity, or a missing/invalid price for a
    LIMIT order.
    """


class ConfigurationError(TradingBotError):
    """Raised when required configuration (e.g. API credentials) is
    missing or invalid.
    """


class OrderExecutionError(TradingBotError):
    """Raised when an order fails to execute for a reason other than
    input validation (e.g. rejected by the exchange, insufficient
    balance, etc.).

    This is typically used to wrap ``BinanceAPIException`` /
    ``BinanceOrderException`` with additional context.
    """


class NetworkError(TradingBotError):
    """Raised when a network-level failure prevents communication
    with the Binance Futures Testnet API (timeouts, DNS failures,
    connection resets, etc.).
    """
