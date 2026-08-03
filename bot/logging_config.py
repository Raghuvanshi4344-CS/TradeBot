"""
Centralized logging configuration for the trading bot.

Logs are written both to the console and to per-order-type log files
under the ``logs/`` directory:

- ``logs/market_order.log`` for MARKET order activity
- ``logs/limit_order.log`` for LIMIT order activity

Each log record includes a timestamp, log level, logger name, and
message. Requests, responses, errors, and stack traces are all routed
through this configuration.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_CONFIGURED_LOGGERS: set[str] = set()


def _ensure_log_dir() -> None:
    """Create the logs directory if it does not already exist."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def get_logger(order_type: str) -> logging.Logger:
    """Return a configured logger for the given order type.

    The returned logger writes to the console (stdout) as well as to
    a dedicated log file: ``market_order.log`` for MARKET orders or
    ``limit_order.log`` for LIMIT orders. Any other order type falls
    back to a generic ``trading_bot.log`` file.

    Args:
        order_type: The order type, e.g. ``"MARKET"`` or ``"LIMIT"``.

    Returns:
        A configured :class:`logging.Logger` instance.
    """
    _ensure_log_dir()

    normalized = (order_type or "GENERAL").strip().upper()
    log_filename = {
        "MARKET": "market_order.log",
        "LIMIT": "limit_order.log",
    }.get(normalized, "trading_bot.log")

    logger_name = f"trading_bot.{normalized.lower()}"
    logger = logging.getLogger(logger_name)

    if logger_name in _CONFIGURED_LOGGERS:
        return logger

    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    file_handler = logging.FileHandler(LOG_DIR / log_filename, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(stream=sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    _CONFIGURED_LOGGERS.add(logger_name)
    return logger
