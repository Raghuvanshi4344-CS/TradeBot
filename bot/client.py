"""
Reusable Binance Futures Testnet client wrapper.

This module wraps ``python-binance``'s ``Client`` class and exposes a
small, well-typed surface (`place_market_order`, `place_limit_order`)
tailored to this project's needs. It centralizes credential loading,
testnet configuration, logging, and error translation into the
project's custom exception types.
"""

from __future__ import annotations

import logging
import os
from typing import Any

from dotenv import load_dotenv

try:
    from binance.client import Client
    from binance.exceptions import BinanceAPIException, BinanceOrderException
except ImportError as exc:  # pragma: no cover - import guard
    raise ImportError(
        "python-binance is required. Install it with: pip install python-binance"
    ) from exc

from requests.exceptions import RequestException

from bot.exceptions import ConfigurationError, NetworkError, OrderExecutionError

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    """A thin, reusable wrapper around the Binance Futures Testnet API.

    Handles authentication, testnet configuration, and translates
    low-level SDK/network exceptions into the project's custom
    exception hierarchy so callers only need to handle a small,
    predictable set of errors.
    """

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        """Initialize the Binance Futures Testnet client.

        Args:
            api_key: Binance API key. If omitted, loaded from the
                ``BINANCE_API_KEY`` environment variable (via ``.env``).
            api_secret: Binance API secret. If omitted, loaded from the
                ``BINANCE_API_SECRET`` environment variable.
            logger: Optional logger instance. Defaults to the module
                logger if not provided.

        Raises:
            ConfigurationError: If API credentials are missing.
        """
        load_dotenv()

        self._logger = logger or logging.getLogger("trading_bot.client")

        resolved_key = api_key or os.getenv("BINANCE_API_KEY")
        resolved_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not resolved_key or not resolved_secret:
            raise ConfigurationError(
                "Missing Binance API credentials. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET in your .env file (see .env.example)."
            )

        try:
            self._client = Client(resolved_key, resolved_secret, testnet=True)
        except (BinanceAPIException, BinanceOrderException) as exc:
            self._logger.error("Failed to initialize Binance client: %s", exc, exc_info=True)
            raise ConfigurationError(
                f"Failed to authenticate/connect to Binance Testnet: {exc}"
            ) from exc
        except RequestException as exc:
            self._logger.error("Network error while initializing Binance client: %s", exc, exc_info=True)
            raise NetworkError(f"Network error while connecting to Binance Testnet: {exc}") from exc

        # Ensure the futures REST endpoints point at the testnet base URL.
        self._client.FUTURES_URL = f"{FUTURES_TESTNET_BASE_URL}/fapi"

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict[str, Any]:
        """Place a MARKET order on Binance Futures Testnet.

        Args:
            symbol: Trading pair symbol, e.g. ``"BTCUSDT"``.
            side: Order side, ``"BUY"`` or ``"SELL"``.
            quantity: Quantity to trade.

        Returns:
            A parsed dictionary describing the order result, containing
            at least: ``order_id``, ``status``, ``executed_qty``,
            ``avg_price``, and ``symbol``.

        Raises:
            OrderExecutionError: If the exchange rejects the order.
            NetworkError: If a network-level failure occurs.
        """
        self._logger.info(
            "Placing MARKET order | symbol=%s side=%s quantity=%s",
            symbol,
            side,
            quantity,
        )
        try:
            response = self._client.futures_create_order(
                symbol=symbol,
                side=side,
                type="MARKET",
                quantity=quantity,
            )
        except (BinanceAPIException, BinanceOrderException) as exc:
            self._logger.error("MARKET order rejected by exchange: %s", exc, exc_info=True)
            raise OrderExecutionError(f"Binance rejected the MARKET order: {exc}") from exc
        except RequestException as exc:
            self._logger.error("Network error while placing MARKET order: %s", exc, exc_info=True)
            raise NetworkError(f"Network error while placing MARKET order: {exc}") from exc

        self._logger.info("MARKET order response: %s", response)
        return self._parse_order_response(response)

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        """Place a LIMIT order on Binance Futures Testnet.

        Args:
            symbol: Trading pair symbol, e.g. ``"BTCUSDT"``.
            side: Order side, ``"BUY"`` or ``"SELL"``.
            quantity: Quantity to trade.
            price: Limit price.
            time_in_force: Time-in-force policy. Defaults to ``"GTC"``
                (Good-Till-Cancelled).

        Returns:
            A parsed dictionary describing the order result, containing
            at least: ``order_id``, ``status``, ``executed_qty``,
            ``avg_price``, and ``symbol``.

        Raises:
            OrderExecutionError: If the exchange rejects the order.
            NetworkError: If a network-level failure occurs.
        """
        self._logger.info(
            "Placing LIMIT order | symbol=%s side=%s quantity=%s price=%s",
            symbol,
            side,
            quantity,
            price,
        )
        try:
            response = self._client.futures_create_order(
                symbol=symbol,
                side=side,
                type="LIMIT",
                quantity=quantity,
                price=price,
                timeInForce=time_in_force,
            )
        except (BinanceAPIException, BinanceOrderException) as exc:
            self._logger.error("LIMIT order rejected by exchange: %s", exc, exc_info=True)
            raise OrderExecutionError(f"Binance rejected the LIMIT order: {exc}") from exc
        except RequestException as exc:
            self._logger.error("Network error while placing LIMIT order: %s", exc, exc_info=True)
            raise NetworkError(f"Network error while placing LIMIT order: {exc}") from exc

        self._logger.info("LIMIT order response: %s", response)
        return self._parse_order_response(response)

    @staticmethod
    def _parse_order_response(response: dict[str, Any]) -> dict[str, Any]:
        """Normalize a raw Binance order response into a consistent shape.

        Args:
            response: The raw dictionary returned by the Binance SDK.

        Returns:
            A dictionary with normalized keys: ``order_id``, ``status``,
            ``executed_qty``, ``avg_price``, ``symbol``, and ``raw``
            (the original response, kept for debugging/logging).
        """
        return {
            "order_id": response.get("orderId"),
            "status": response.get("status"),
            "executed_qty": response.get("executedQty"),
            "avg_price": response.get("avgPrice", response.get("price")),
            "symbol": response.get("symbol"),
            "raw": response,
        }
