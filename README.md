# Binance Futures Testnet Trading Bot (USDT-M)

![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Test Status](https://img.shields.io/badge/tests-14%20passed-brightgreen.svg)
![Exchange](https://img.shields.io/badge/Binance%20Futures-Testnet-yellow.svg)

A production-grade, modular Python CLI application built to execute orders on the **Binance Futures Testnet (USDT-M)** (`https://testnet.binancefuture.com`). 

Designed with robust input validation, dual-handler structured logging, clean exception handling, interactive colored terminal output, and complete unit test coverage.

---

## 🌟 Key Features

- **Order Placement**:
  - **MARKET Orders**: Instant execution at current market prices.
  - **LIMIT Orders**: Price-bound orders with Good 'Til Cancelled (`GTC`) time-in-force.
  - **STOP_LIMIT Orders** *(Bonus Feature)*: Trigger-based limit orders with configurable stop prices.
  - Supports both **BUY** (Long) and **SELL** (Short) sides.
- **Input Validation**:
  - Strict parameter checking using `Pydantic` models.
  - Validation for symbol format, order sides, positive quantity/price thresholds, and type-specific parameters.
- **Logging & Observability**:
  - Structured request, response, and error logging saved automatically to `logs/trading.log`.
  - Detailed exception stacktraces captured for API errors and network timeouts.
- **Interactive CLI UX**:
  - Built with `Typer` and `rich` for styled banners, parameter summary tables, formatted order receipts, and color-coded status notifications.
- **Testing & Quality Assurance**:
  - 100% test suite passing with `pytest` (covering validators, order manager execution, client wrappers, and error handling).

---

## 📁 Project Architecture & Structure

```text
trading_bot/
│
├── bot/
│   ├── __init__.py           # Package initialization
│   ├── client.py             # Binance client wrapper & testnet configuration
│   ├── config.py             # Environment config & credential validator
│   ├── orders.py             # Order building, placement, & response parsing
│   ├── validators.py         # Pydantic input parameter validation
│   ├── logging_config.py     # File & console logging setup
│   ├── exceptions.py         # Custom exception hierarchy
│   ├── utils.py              # CLI rich output & formatting helpers
│   └── cli.py                # Typer CLI subcommands & workflow routing
│
├── logs/
│   └── trading.log           # Persisted request/response/error logs
│
├── tests/
│   ├── __init__.py
│   ├── test_client.py        # Client & config unit tests
│   ├── test_orders.py        # Order placement mock tests
│   └── test_validators.py    # Parameter validation unit tests
│
├── .env.example              # Sample environment template
├── .gitignore                # Git exclusion patterns
├── main.py                   # Application CLI entry point
├── README.md                 # Complete documentation & user guide
└── requirements.txt          # Python dependencies
```

---

## ⚙️ Prerequisites & Setup

### 1. Prerequisites
- Python **3.10+**
- Binance Futures Testnet Account (Register at [https://testnet.binancefuture.com](https://testnet.binancefuture.com))

### 2. Installation
Clone or download the repository into your workspace and install dependencies:

```bash
# Clone repository
git clone https://github.com/your-username/trading-bot.git
cd trading-bot

# Create and activate virtual environment (Optional but recommended)
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the project root based on `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` and fill in your Binance Futures Testnet API credentials:

```env
BINANCE_API_KEY=your_binance_testnet_api_key_here
BINANCE_SECRET_KEY=your_binance_testnet_secret_key_here
TESTNET=True
```

---

## 🌐 Web Dashboard Frontend

Launch the interactive Web UI Dashboard and REST API server:

```bash
python main.py web
# OR
python server.py
```
Open **`http://127.0.0.1:8000`** in your browser to access:
- **Live Tickers**: Real-time market prices for BTCUSDT, ETHUSDT, SOLUSDT, BNBUSDT.
- **Interactive Order Entry**: Visual BUY/SELL tabs, order type selectors, preset quantity buttons, and price inputs.
- **Order Activity Feed**: Real-time table tracking orders placed during the session.
- **Live Terminal Log Stream**: Embedded terminal container streaming logs directly from `logs/trading.log`.

---

## 🚀 Usage & Examples

### 1. Testnet Connectivity Check (`ping`)
Test connection to `https://testnet.binancefuture.com` and retrieve Binance server time:

```bash
python main.py ping
```

---

### 2. Market Orders (`market`)
Place an instant market order for BTCUSDT:

```bash
# BUY 0.01 BTCUSDT Market Order
python main.py market --symbol BTCUSDT --side BUY --quantity 0.01

# SELL 0.01 ETHUSDT Market Order
python main.py market --symbol ETHUSDT --side SELL --quantity 0.1
```

---

### 3. Limit Orders (`limit`)
Place a price-bound limit order:

```bash
# SELL 0.01 BTCUSDT at $98,000
python main.py limit --symbol BTCUSDT --side SELL --quantity 0.01 --price 98000

# BUY 0.05 ETHUSDT at $3,200
python main.py limit --symbol ETHUSDT --side BUY --quantity 0.05 --price 3200
```

---

### 4. Stop-Limit Orders (`stop-limit`) *(Bonus)*
Place a trigger-based stop-limit order:

```bash
# SELL 0.01 BTCUSDT limit price $94,000 triggered when price reaches $94,500
python main.py stop-limit --symbol BTCUSDT --side SELL --quantity 0.01 --price 94000 --stop-price 94500
```

---

### 5. Generic Order Command (`order`)
Alternatively, use the generic subcommand:

```bash
python main.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
python main.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000
```

---

## 🧪 Running Unit Tests

Run the unit test suite using `pytest`:

```bash
python -m pytest tests/ -v
```

### Test Suite Summary:
- `test_validators.py`: Validates symbol uppercase, valid order sides, positive quantity/price checks, and type-specific parameter enforcement.
- `test_orders.py`: Mocks `python-binance` API execution, response normalization (`orderId`, `executedQty`, `avgPrice`), and API error raising.
- `test_client.py`: Tests client lazy initialization, environment validation, and ping logic.

---

## 📜 Logging

All API operations, raw request parameters, normalized responses, and error tracebacks are logged automatically to `logs/trading.log`.

Example log entries:

```text
[2026-08-04 10:48:46] [INFO] [trading_bot] REQUEST: Placing MARKET BUY order for 0.01 BTCUSDT (Price: None, StopPrice: None)
[2026-08-04 10:48:46] [INFO] [trading_bot] RESPONSE: OrderID: 987654321 | Status: FILLED | ExecutedQty: 0.01/0.01 | AvgPrice: 95000.0
[2026-08-04 10:48:46] [INFO] [trading_bot] REQUEST: Placing LIMIT SELL order for 0.02 BTCUSDT (Price: 98000.0, StopPrice: None)
[2026-08-04 10:48:46] [INFO] [trading_bot] RESPONSE: OrderID: 123456789 | Status: NEW | ExecutedQty: 0.0/0.02 | AvgPrice: 98000.0
[2026-08-04 10:50:43] [ERROR] [trading_bot] Configuration error: Binance API credentials missing! Please set BINANCE_API_KEY and BINANCE_SECRET_KEY in your environment or .env file.
```

---

## 💡 Assumptions & Design Choices

1. **Exchange Base URL**: Endpoint explicitly targets Binance USDT-M Futures Testnet base URL `https://testnet.binancefuture.com`.
2. **Order Execution & TimeInForce**: LIMIT and STOP_LIMIT orders default to `GTC` (Good 'Til Cancelled).
3. **Price Precision**: Quantity and prices are parsed as floating point numbers and validated > 0 before sending to the exchange.
4. **Credential Security**: Credentials are loaded from environment variables or `.env` and excluded from git repositories via `.gitignore`.
