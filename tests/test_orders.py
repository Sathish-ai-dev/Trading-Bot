"""
Unit tests for bot.orders module using unittest.mock.
"""

from unittest.mock import MagicMock
import pytest
from binance.exceptions import BinanceAPIException

from bot.exceptions import BinanceAPIError
from bot.orders import OrderManager
from bot.validators import validate_order_params


def test_execute_market_order_success():
    mock_client = MagicMock()
    mock_client.futures_create_order.return_value = {
        "orderId": 987654321,
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
        "status": "FILLED",
        "origQty": "0.01",
        "executedQty": "0.01",
        "cumQuote": "950.00",
        "avgPrice": "95000.00",
        "clientOrderId": "test_client_order_id",
    }

    wrapper = MagicMock()
    wrapper.get_client.return_value = mock_client

    manager = OrderManager(client=wrapper)
    req = validate_order_params(symbol="BTCUSDT", side="BUY", order_type="MARKET", quantity=0.01)

    res = manager.execute_order(req)

    assert res["orderId"] == 987654321
    assert res["status"] == "FILLED"
    assert res["executedQty"] == 0.01
    assert res["avgPrice"] == 95000.0
    mock_client.futures_create_order.assert_called_once_with(
        symbol="BTCUSDT",
        side="BUY",
        type="MARKET",
        quantity=0.01,
    )


def test_execute_limit_order_success():
    mock_client = MagicMock()
    mock_client.futures_create_order.return_value = {
        "orderId": 123456789,
        "symbol": "BTCUSDT",
        "side": "SELL",
        "type": "LIMIT",
        "status": "NEW",
        "origQty": "0.02",
        "executedQty": "0.00",
        "price": "98000.00",
        "avgPrice": "0.00",
        "clientOrderId": "test_limit_id",
    }

    wrapper = MagicMock()
    wrapper.get_client.return_value = mock_client

    manager = OrderManager(client=wrapper)
    req = validate_order_params(
        symbol="BTCUSDT",
        side="SELL",
        order_type="LIMIT",
        quantity=0.02,
        price=98000.0,
    )

    res = manager.execute_order(req)

    assert res["orderId"] == 123456789
    assert res["status"] == "NEW"
    assert res["price"] == 98000.0
    mock_client.futures_create_order.assert_called_once_with(
        symbol="BTCUSDT",
        side="SELL",
        type="LIMIT",
        quantity=0.02,
        price="98000.0",
        timeInForce="GTC",
    )


def test_execute_order_binance_api_exception():
    mock_client = MagicMock()
    response_mock = MagicMock()
    response_mock.status_code = 400
    response_mock.text = '{"code":-1121,"msg":"Invalid symbol."}'
    
    mock_client.futures_create_order.side_effect = BinanceAPIException(
        response=response_mock,
        status_code=400,
        text='{"code":-1121,"msg":"Invalid symbol."}'
    )

    wrapper = MagicMock()
    wrapper.get_client.return_value = mock_client

    manager = OrderManager(client=wrapper)
    req = validate_order_params(symbol="INVALID", side="BUY", order_type="MARKET", quantity=0.01)

    with pytest.raises(BinanceAPIError):
        manager.execute_order(req)
