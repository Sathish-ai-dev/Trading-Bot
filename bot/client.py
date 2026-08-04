"""
Binance API Client Wrapper for Binance USDT-M Futures Testnet.
"""

from typing import Any, Dict
import requests
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.config import Config
from bot.exceptions import BinanceAPIError, NetworkError
from bot.logging_config import logger


class BinanceFuturesClient:
    """
    Wrapper class around python-binance Client configured specifically
    for Binance Futures USDT-M Testnet.
    """

    def __init__(self, config: Config | None = None):
        self.config = config or Config.load()
        self._client: Client | None = None

    def get_client(self) -> Client:
        """
        Lazy-initializes and returns the python-binance Client instance.
        """
        if self._client is None:
            # Validate credentials if needed, though ping can run unauthenticated
            try:
                self._client = Client(
                    api_key=self.config.api_key,
                    api_secret=self.config.api_secret,
                    testnet=self.config.testnet,
                )
                # Explicitly enforce Binance Futures Testnet base URL if testnet is enabled
                if self.config.testnet:
                    self._client.FUTURES_URL = "https://testnet.binancefuture.com/fapi/v1"

                # Synchronize timestamp offset to prevent clock skew error (-1021)
                self.sync_time()
                
                logger.debug(f"Initialized Binance Client (testnet={self.config.testnet}, base_url={self.config.base_url})")
            except Exception as e:
                logger.error(f"Failed to initialize Binance Client: {e}", exc_info=True)
                raise NetworkError(f"Failed to initialize Binance client: {e}") from e

        return self._client

    def sync_time(self) -> None:
        """
        Synchronize timestamp offset between local clock and Binance server time
        to prevent Binance API Error -1021 (timestamp out of sync).
        """
        if self._client is None:
            return
        try:
            import time
            res = self._client.futures_time()
            server_time = res.get("serverTime")
            if server_time:
                local_time = int(time.time() * 1000)
                self._client.timestamp_offset = server_time - local_time
                logger.debug(f"Synchronized Binance timestamp offset: {self._client.timestamp_offset} ms")
        except Exception as e:
            logger.warning(f"Failed to sync time with Binance server: {e}")

    def ping(self) -> bool:
        """
        Ping Binance Futures Testnet server to test connectivity.
        Returns True if successful.
        """
        try:
            client = self.get_client()
            res = client.futures_ping()
            logger.info("Successfully pinged Binance Futures Testnet.")
            return res == {} or res is not None
        except BinanceAPIException as e:
            logger.error(f"Binance API error during ping: {e.status_code} - {e.message}")
            raise BinanceAPIError(e.message, code=e.code, response=e.response) from e
        except (BinanceRequestException, requests.exceptions.RequestException) as e:
            logger.error(f"Network error during ping: {e}")
            raise NetworkError(f"Network error pinging Binance Testnet: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error during ping: {e}")
            raise NetworkError(f"Unexpected connectivity error: {e}") from e

    def get_server_time(self) -> Dict[str, Any]:
        """
        Fetch server time from Binance Futures Testnet.
        """
        try:
            client = self.get_client()
            server_time = client.futures_time()
            logger.info(f"Retrieved server time: {server_time}")
            return server_time
        except BinanceAPIException as e:
            raise BinanceAPIError(e.message, code=e.code, response=e.response) from e
        except (BinanceRequestException, requests.exceptions.RequestException) as e:
            raise NetworkError(f"Network error fetching server time: {e}") from e

    def get_exchange_info(self) -> Dict[str, Any]:
        """
        Fetch exchange info for Binance Futures Testnet.
        """
        try:
            client = self.get_client()
            return client.futures_exchange_info()
        except BinanceAPIException as e:
            raise BinanceAPIError(e.message, code=e.code, response=e.response) from e
        except (BinanceRequestException, requests.exceptions.RequestException) as e:
            raise NetworkError(f"Network error fetching exchange info: {e}") from e
