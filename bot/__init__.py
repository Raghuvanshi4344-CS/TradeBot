"""
trading_bot.bot
================

Core package for the Binance Futures Testnet trading bot.

This package exposes a reusable client wrapper (``BinanceClient``),
order placement helpers (``place_market_order`` / ``place_limit_order``),
input validators, custom exceptions, and a centralized logging
configuration.
"""

__version__ = "1.0.0"

__all__ = [
    "client",
    "orders",
    "validators",
    "logging_config",
    "exceptions",
]
