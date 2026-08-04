"""
Unit tests for bot.client and bot.config modules.
"""

from unittest.mock import MagicMock
import pytest

from bot.client import BinanceFuturesClient
from bot.config import Config
from bot.exceptions import ConfigurationError


def test_config_validation_missing_credentials():
    config = Config(api_key="", api_secret="", testnet=True)
    with pytest.raises(ConfigurationError, match="Binance API credentials missing"):
        config.validate_credentials()


def test_client_ping_success():
    mock_binance = MagicMock()
    mock_binance.futures_ping.return_value = {}

    wrapper = BinanceFuturesClient()
    wrapper._client = mock_binance

    assert wrapper.ping() is True
    mock_binance.futures_ping.assert_called_once()


def test_client_server_time():
    mock_binance = MagicMock()
    mock_binance.futures_time.return_value = {"serverTime": 1700000000000}

    wrapper = BinanceFuturesClient()
    wrapper._client = mock_binance

    res = wrapper.get_server_time()
    assert res["serverTime"] == 1700000000000
    mock_binance.futures_time.assert_called_once()
