"""
Custom Exception Classes for Binance Trading Bot.
"""


class TradingBotError(Exception):
    """Base exception class for all trading bot errors."""

    def __init__(self, message: str, original_exception: Exception | None = None):
        super().__init__(message)
        self.message = message
        self.original_exception = original_exception


class ValidationError(TradingBotError):
    """Raised when user input or parameter validation fails."""
    pass


class BinanceAPIError(TradingBotError):
    """Raised when Binance API returns an error response."""

    def __init__(self, message: str, code: int | None = None, response: dict | None = None):
        super().__init__(message)
        self.code = code
        self.response = response


class NetworkError(TradingBotError):
    """Raised when network, connection, or timeout issues occur."""
    pass


class ConfigurationError(TradingBotError):
    """Raised when application configuration or credentials are invalid or missing."""
    pass
