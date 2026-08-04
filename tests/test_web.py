"""
Unit and integration tests for FastAPI REST API endpoints.
"""

from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
import pytest

from server import app

client = TestClient(app)


def test_serve_index():
    response = client.get("/")
    assert response.status_code == 200
    assert "Binance Futures Testnet" in response.text


def test_api_ping():
    with patch("server.BinanceFuturesClient") as mock_client_cls:
        mock_instance = MagicMock()
        mock_instance.get_server_time.return_value = {"serverTime": 1785827000000}
        mock_instance.config.testnet = True
        mock_client_cls.return_value = mock_instance

        response = client.get("/api/ping")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "online"
        assert data["server_time"] == 1785827000000


def test_api_ticker():
    with patch("server.BinanceFuturesClient") as mock_client_cls:
        mock_instance = MagicMock()
        mock_binance = MagicMock()
        mock_binance.futures_symbol_ticker.return_value = {"symbol": "BTCUSDT", "price": "63581.40"}
        mock_instance.get_client.return_value = mock_binance
        mock_client_cls.return_value = mock_instance

        response = client.get("/api/ticker?symbol=BTCUSDT")
        assert response.status_code == 200
        data = response.json()
        assert data["symbol"] == "BTCUSDT"
        assert data["price"] == "63581.40"


def test_api_place_market_order_success():
    with patch("server.OrderManager") as mock_manager_cls:
        mock_manager = MagicMock()
        mock_manager.execute_order.return_value = {
            "orderId": 998877,
            "symbol": "BTCUSDT",
            "side": "BUY",
            "type": "MARKET",
            "status": "FILLED",
            "origQty": 0.01,
            "executedQty": 0.01,
            "price": 0.0,
            "avgPrice": 63581.4,
        }
        mock_manager_cls.return_value = mock_manager

        payload = {
            "symbol": "BTCUSDT",
            "side": "BUY",
            "order_type": "MARKET",
            "quantity": 0.01,
        }

        response = client.post("/api/orders", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["order"]["orderId"] == 998877


def test_api_place_order_validation_error():
    payload = {
        "symbol": "BTCUSDT",
        "side": "INVALID_SIDE",
        "order_type": "MARKET",
        "quantity": 0.01,
    }

    response = client.post("/api/orders", json=payload)
    assert response.status_code == 422


def test_api_get_logs():
    response = client.get("/api/logs")
    assert response.status_code == 200
    data = response.json()
    assert "logs" in data
    assert isinstance(data["logs"], list)
