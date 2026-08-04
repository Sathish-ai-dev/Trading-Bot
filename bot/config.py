"""
Configuration management for Binance Futures Trading Bot.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

from bot.exceptions import ConfigurationError

# Load environment variables from .env file if available
load_dotenv()


@dataclass
class Config:
    """Application configuration settings."""

    api_key: str
    api_secret: str
    testnet: bool = True
    base_url: str = "https://testnet.binancefuture.com"

    @classmethod
    def load(cls) -> "Config":
        """
        Load configuration from environment variables.
        """
        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_SECRET_KEY", "").strip()
        testnet_str = os.getenv("TESTNET", "True").strip().lower()
        testnet = testnet_str in ("true", "1", "yes")

        return cls(
            api_key=api_key,
            api_secret=api_secret,
            testnet=testnet,
            base_url="https://testnet.binancefuture.com" if testnet else "https://fapi.binance.com",
        )

    def validate_credentials(self) -> None:
        """
        Ensure API credentials are present.
        Raises ConfigurationError if missing.
        """
        if not self.api_key or not self.api_secret:
            raise ConfigurationError(
                "Binance API credentials missing! Please set BINANCE_API_KEY and BINANCE_SECRET_KEY "
                "in your environment or .env file."
            )
