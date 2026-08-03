#!/usr/bin/env python3
"""
Command-line interface for placing MARKET and LIMIT orders on Binance
Futures Testnet (USDT-M).

Examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000
"""

from __future__ import annotations

import argparse
import sys
from typing import Any

from colorama import Fore, Style, init as colorama_init
from requests.exceptions import RequestException

from bot.client import BinanceClient
from bot.exceptions import (
    ConfigurationError,
    NetworkError,
    OrderExecutionError,
    ValidationError,
)
from bot.logging_config import get_logger
from bot.orders import place_order
from bot.validators import validate_order_request

colorama_init(autoreset=True)


def build_arg_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser.

    Returns:
        A configured :class:`argparse.ArgumentParser`.
    """
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M).",
        epilog=(
            "Examples:\n"
            "  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001\n"
            "  python cli.py --symbol BTCUSDT --side SELL --type LIMIT "
            "--quantity 0.001 --price 120000"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT"
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        choices=["MARKET", "LIMIT"],
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity", required=True, type=float, help="Quantity to trade (must be > 0)"
    )
    parser.add_argument(
        "--price",
        required=False,
        type=float,
        default=None,
        help="Limit price (required only for LIMIT orders)",
    )
    return parser


def print_order_summary(symbol: str, side: str, order_type: str, quantity: float, price: float | None) -> None:
    """Print a formatted order summary before submission.

    Args:
        symbol: Trading pair symbol.
        side: Order side.
        order_type: Order type.
        quantity: Quantity to trade.
        price: Limit price, or ``None`` for MARKET orders.
    """
    print(f"\n{Fore.BLUE}{Style.BRIGHT}Order Summary{Style.RESET_ALL}")
    print(f"{Fore.BLUE}-------------{Style.RESET_ALL}")
    print(f"Symbol   : {symbol}")
    print(f"Side     : {side}")
    print(f"Type     : {order_type}")
    print(f"Quantity : {quantity}")
    print(f"Price    : {price if price is not None else 'N/A (MARKET order)'}\n")


def print_order_result(result: dict[str, Any]) -> None:
    """Print a formatted, successful order result.

    Args:
        result: The parsed order result dictionary returned by
            :func:`bot.orders.place_order`.
    """
    print(f"{Fore.GREEN}{Style.BRIGHT}Order placed successfully!{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Order ID       : {result.get('order_id')}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Status         : {result.get('status')}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Executed Qty   : {result.get('executed_qty')}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Average Price  : {result.get('avg_price')}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Symbol         : {result.get('symbol')}{Style.RESET_ALL}")


def print_error(message: str) -> None:
    """Print a formatted error message.

    Args:
        message: The error message to display.
    """
    print(f"{Fore.RED}{Style.BRIGHT}Error: {message}{Style.RESET_ALL}", file=sys.stderr)


def print_warning(message: str) -> None:
    """Print a formatted warning message.

    Args:
        message: The warning message to display.
    """
    print(f"{Fore.YELLOW}Warning: {message}{Style.RESET_ALL}")


def main(argv: list[str] | None = None) -> int:
    """CLI entry point.

    Args:
        argv: Optional list of command-line arguments (for testing).
            Defaults to ``sys.argv[1:]`` when not provided.

    Returns:
        Process exit code: ``0`` on success, ``1`` on failure.
    """
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    logger = get_logger(args.order_type)

    try:
        # Validate input up front so validation errors are reported
        # even before any network/credential setup takes place.
        validated = validate_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        print_order_summary(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
        )

        client = BinanceClient(logger=logger)
        result = place_order(
            client=client,
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
        )
        print_order_result(result)
        return 0

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print_error(str(exc))
        return 1
    except ConfigurationError as exc:
        logger.error("Configuration error: %s", exc)
        print_error(str(exc))
        return 1
    except (NetworkError, RequestException) as exc:
        logger.error("Network error: %s", exc, exc_info=True)
        print_error(f"Network error while contacting Binance: {exc}")
        return 1
    except OrderExecutionError as exc:
        logger.error("Order execution error: %s", exc, exc_info=True)
        print_error(str(exc))
        return 1
    except Exception as exc:  # noqa: BLE001 - final safety net
        logger.critical("Unexpected error: %s", exc, exc_info=True)
        print_error(f"Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
