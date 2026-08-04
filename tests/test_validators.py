"""
Unit tests for bot.validators module.
"""

import pytest
from bot.exceptions import ValidationError
from bot.validators import OrderSide, OrderType, validate_order_params


def test_validate_valid_market_order():
    req = validate_order_params(
        symbol="btcusdt",
        side="buy",
        order_type="market",
        quantity=0.01,
    )
    assert req.symbol == "BTCUSDT"
    assert req.side == OrderSide.BUY
    assert req.order_type == OrderType.MARKET
    assert req.quantity == 0.01


def test_validate_valid_limit_order():
    req = validate_order_params(
        symbol="ETHUSDT",
        side="SELL",
        order_type="LIMIT",
        quantity=0.5,
        price=3500.0,
    )
    assert req.symbol == "ETHUSDT"
    assert req.side == OrderSide.SELL
    assert req.order_type == OrderType.LIMIT
    assert req.quantity == 0.5
    assert req.price == 3500.0


def test_validate_valid_stop_limit_order():
    req = validate_order_params(
        symbol="BTCUSDT",
        side="BUY",
        order_type="STOP_LIMIT",
        quantity=0.1,
        price=94000.0,
        stop_price=94500.0,
    )
    assert req.order_type == OrderType.STOP_LIMIT
    assert req.price == 94000.0
    assert req.stop_price == 94500.0


def test_invalid_symbol():
    with pytest.raises(ValidationError, match="Symbol must be non-empty alphanumeric"):
        validate_order_params(symbol="BTC-USDT!", side="BUY", order_type="MARKET", quantity=0.01)


def test_invalid_side():
    with pytest.raises(ValidationError, match="Side must be 'BUY' or 'SELL'"):
        validate_order_params(symbol="BTCUSDT", side="HOLD", order_type="MARKET", quantity=0.01)


def test_invalid_quantity():
    with pytest.raises(ValidationError):
        validate_order_params(symbol="BTCUSDT", side="BUY", order_type="MARKET", quantity=-0.5)


def test_limit_order_missing_price():
    with pytest.raises(ValidationError, match="Price is required and must be > 0 for LIMIT orders"):
        validate_order_params(symbol="BTCUSDT", side="BUY", order_type="LIMIT", quantity=0.01)


def test_stop_limit_order_missing_stop_price():
    with pytest.raises(ValidationError, match="Stop price .* is required"):
        validate_order_params(
            symbol="BTCUSDT",
            side="BUY",
            order_type="STOP_LIMIT",
            quantity=0.01,
            price=90000.0,
        )
