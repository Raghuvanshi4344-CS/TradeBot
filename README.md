# Trading Bot — Binance Futures Testnet (USDT-M)

A production-quality Python CLI application for placing **MARKET** and
**LIMIT** orders on the **Binance Futures Testnet** (USDT-M), built with
`python-binance`. The project emphasizes clean, modular, type-hinted,
PEP8-compliant code with robust validation, structured logging, and
clear CLI output.

## Project Overview

`trading_bot` is a command-line tool that lets you submit orders to
Binance's USDT-M Futures **Testnet** environment
(`https://testnet.binancefuture.com`) without risking real funds. It is
designed as a small but complete trading utility with:

- A reusable `BinanceClient` wrapper around `python-binance`
- Input validation with meaningful error messages
- Structured logging to both console and file (separate logs for
  MARKET and LIMIT orders)
- A colorized CLI (via `colorama`) that prints an order summary before
  submission and a clean result/error report afterward
- A layered architecture (`cli.py` → `bot/orders.py` →
  `bot/client.py`) that keeps concerns separated and testable

> ⚠️ This project talks to the **Binance Futures TESTNET** only. It is
> intended for learning, evaluation, and development purposes — not
> for live trading.

## Folder Structure

```
trading_bot/
│
├── bot/
│   ├── __init__.py           # Package init
│   ├── client.py              # BinanceClient wrapper (place_market_order, place_limit_order)
│   ├── orders.py               # High-level order placement functions used by the CLI
│   ├── validators.py           # Input validation helpers
│   ├── logging_config.py       # Centralized logging setup (console + file)
│   └── exceptions.py           # Custom exception hierarchy
│
├── logs/
│   ├── market_order.log        # MARKET order log (created/appended at runtime)
│   └── limit_order.log         # LIMIT order log (created/appended at runtime)
│
├── .env.example                 # Template for required environment variables
├── cli.py                        # CLI entry point (argparse)
├── README.md                     # This file
├── requirements.txt              # Python dependencies
└── .gitignore                    # Files/folders excluded from version control
```

## Requirements

- Python 3.11+
- A free Binance Futures Testnet account and API key/secret

## Installation

### 1. Clone or extract the project

```bash
cd trading_bot
```

### 2. Create and activate a virtual environment

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create your `.env` file

Copy the example file and fill in your Testnet API credentials:

```bash
cp .env.example .env
```

Then edit `.env`:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> API keys are **never** hardcoded in the source. They are always
> loaded from environment variables via `python-dotenv`.

## How to Obtain Binance Futures Testnet API Keys

1. Go to the Binance Futures Testnet portal:
   `https://testnet.binancefuture.com`
2. Log in using your GitHub account (the Testnet uses GitHub OAuth for
   authentication — no real Binance account is required).
3. Once logged in, navigate to the **API Key** section of the Testnet
   dashboard.
4. Generate a new API Key/Secret pair.
5. Copy the key and secret into your `.env` file as shown above.
6. (Optional) Use the Testnet **faucet/balance** feature to top up your
   Testnet USDT balance so you can place orders.

## Usage

Show CLI help:

```bash
python cli.py --help
```

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000
```

### CLI Arguments

| Argument     | Required          | Description                                  |
|--------------|--------------------|-----------------------------------------------|
| `--symbol`   | Yes                | Trading pair symbol, e.g. `BTCUSDT`           |
| `--side`     | Yes                | `BUY` or `SELL`                               |
| `--type`     | Yes                | `MARKET` or `LIMIT`                           |
| `--quantity` | Yes                | Quantity to trade (must be > 0)               |
| `--price`    | Only for `LIMIT`   | Limit price (must be > 0)                     |

### Example Output

```
Order Summary
-------------
Symbol   : BTCUSDT
Side     : BUY
Type     : MARKET
Quantity : 0.001
Price    : N/A (MARKET order)

Order placed successfully!
Order ID       : 123456789
Status         : FILLED
Executed Qty   : 0.001
Average Price  : 65000.10
Symbol         : BTCUSDT
```

On failure, a clean, single-line error is printed in red, e.g.:

```
Error: Binance rejected the MARKET order: APIError(code=-2019): Margin is insufficient.
```

## Logging

All requests, responses, and errors (including stack traces) are logged
to both the console and dedicated log files:

- `logs/market_order.log` — all MARKET order activity
- `logs/limit_order.log` — all LIMIT order activity

Each log entry includes a timestamp, log level, logger name, and
message, for example:

```
2025-01-01 12:00:00 | INFO     | trading_bot.market | Placing MARKET order | symbol=BTCUSDT side=BUY quantity=0.001
2025-01-01 12:00:01 | INFO     | trading_bot.market | MARKET order response: {...}
```

## Error Handling

The application handles the following error categories distinctly, and
always prints a clean, human-readable message (never a raw traceback)
to the terminal:

- **Validation errors** — invalid/missing CLI arguments (e.g. empty
  symbol, invalid side/type, non-positive quantity, missing price for
  LIMIT orders)
- **Configuration errors** — missing/invalid API credentials
- **Network errors** — connection timeouts, DNS failures, etc.
- **`BinanceAPIException` / `BinanceOrderException`** — order rejected
  by the exchange (e.g. insufficient margin, invalid symbol, filter
  failures)
- **Unexpected errors** — any other exception, caught as a final
  safety net

Full stack traces are always written to the log files for debugging,
even when the console only shows a short summary.

## Assumptions

- The Binance Futures Testnet is used exclusively (`testnet=True` in
  the `python-binance` client, with the futures base URL pointed at
  `https://testnet.binancefuture.com`).
- LIMIT orders use `GTC` (Good-Till-Cancelled) as the time-in-force
  policy by default.
- Quantity and price precision/step-size filters (e.g. `LOT_SIZE`,
  `PRICE_FILTER`) are enforced by the exchange itself; this CLI does
  not attempt to pre-round values to a symbol's precision, since exact
  filters vary per symbol and can change over time. If Binance rejects
  an order due to precision, the exchange's error message is
  surfaced directly.
- Only `MARKET` and `LIMIT` order types are supported, per the
  assignment scope (no `STOP`, `STOP_MARKET`, `TAKE_PROFIT`, etc.).
- The user is responsible for funding their Testnet futures wallet
  with test USDT before placing orders.




## Disclaimer

This tool is provided for educational/evaluation purposes and interacts
only with the Binance Futures **Testnet**. Do not modify it to point at
production Binance endpoints without fully understanding the financial
risk involved.
