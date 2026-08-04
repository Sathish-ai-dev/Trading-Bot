"""
FastAPI REST API Server for Binance Futures Testnet Trading Bot.
Serves Web UI dashboard and REST endpoints for orders, tickers, and logs.
"""

from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

from bot.client import BinanceFuturesClient
from bot.config import Config
from bot.exceptions import ConfigurationError, TradingBotError, ValidationError
from bot.logging_config import LOG_FILE, logger
from bot.orders import OrderManager
from bot.validators import validate_order_params

# Path definitions
BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"

app = FastAPI(
    title="Binance Futures Testnet Trading Bot API",
    description="REST API and Web UI for Binance Futures Testnet Trading Bot",
    version="1.0.0",
)

# Enable CORS for browser interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static web assets
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


class OrderApiPayload(BaseModel):
    symbol: str = Field(..., example="BTCUSDT")
    side: str = Field(..., example="BUY")
    order_type: str = Field(..., example="MARKET")
    quantity: float = Field(..., gt=0, example=0.01)
    price: Optional[float] = Field(None, example=65000.0)
    stop_price: Optional[float] = Field(None, example=64800.0)


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    """Serve main Web Dashboard index.html."""
    index_path = WEB_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index_path)


@app.get("/api/ping")
async def api_ping():
    """Ping Binance Futures Testnet server."""
    try:
        client_wrapper = BinanceFuturesClient()
        server_time_info = client_wrapper.get_server_time()
        return {
            "status": "online",
            "testnet": client_wrapper.config.testnet,
            "server_time": server_time_info.get("serverTime"),
        }
    except Exception as e:
        logger.warning(f"API Ping failed: {e}")
        return {"status": "error", "message": str(e)}


@app.get("/api/ticker")
async def get_ticker(symbol: str = Query("BTCUSDT", description="Trading pair symbol")):
    """Get current ticker mark price for symbol."""
    try:
        client_wrapper = BinanceFuturesClient()
        client = client_wrapper.get_client()
        ticker = client.futures_symbol_ticker(symbol=symbol.upper())
        return {"symbol": ticker.get("symbol"), "price": ticker.get("price")}
    except Exception as e:
        logger.warning(f"Ticker fetch failed for {symbol}: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/orders")
async def place_order(payload: OrderApiPayload):
    """Place MARKET, LIMIT, or STOP_LIMIT order on Binance Futures Testnet."""
    try:
        # Validate order parameters
        req = validate_order_params(
            symbol=payload.symbol,
            side=payload.side,
            order_type=payload.order_type,
            quantity=payload.quantity,
            price=payload.price,
            stop_price=payload.stop_price,
        )

        manager = OrderManager()
        result = manager.execute_order(req)
        return {"success": True, "order": result}

    except ValidationError as e:
        logger.warning(f"Web API order validation failed: {e}")
        raise HTTPException(status_code=422, detail=str(e.message))
    except ConfigurationError as e:
        logger.error(f"Web API configuration error: {e}")
        raise HTTPException(status_code=401, detail=str(e.message))
    except TradingBotError as e:
        logger.error(f"Web API order execution error: {e}")
        raise HTTPException(status_code=400, detail=str(e.message))
    except Exception as e:
        logger.error(f"Unexpected Web API error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Unexpected server error: {e}")


@app.get("/api/logs")
async def get_logs(lines: int = Query(50, ge=1, le=200)):
    """Fetch recent lines from logs/trading.log."""
    if not LOG_FILE.exists():
        return {"logs": ["No logs recorded yet."]}
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            all_lines = f.readlines()
            recent_lines = [line.strip() for line in all_lines[-lines:] if line.strip()]
            return {"logs": recent_lines}
    except Exception as e:
        return {"logs": [f"Error reading log file: {e}"]}


def start_server(host: str = "127.0.0.1", port: int = 8000):
    """Start Uvicorn server."""
    logger.info(f"Starting Web UI Server on http://{host}:{port}")
    uvicorn.run("server:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    start_server()
