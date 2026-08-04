"""
Order execution module for Binance Futures Testnet Trading Bot.
Manages order request building, execution via client, response parsing, and logging.
"""

from typing import Any, Dict
from binance.exceptions import BinanceAPIException, BinanceRequestException
import requests

from bot.client import BinanceFuturesClient
from bot.exceptions import BinanceAPIError, NetworkError, ValidationError
from bot.logging_config import logger
from bot.validators import OrderRequest, OrderSide, OrderType, validate_order_params


class OrderManager:
    """
    Manages building, logging, and executing orders on Binance Futures Testnet.
    """

    def __init__(self, client: BinanceFuturesClient | None = None):
        self.client_wrapper = client or BinanceFuturesClient()

    def _extract_avg_price(self, response: Dict[str, Any], default_price: float = 0.0) -> float:
        """
        Extract or compute average execution price from Binance order response.
        """
        if "avgPrice" in response and float(response["avgPrice"]) > 0:
            return float(response["avgPrice"])

        executed_qty = float(response.get("executedQty", 0))
        cum_quote = float(response.get("cumQuote", 0))

        if executed_qty > 0 and cum_quote > 0:
            return cum_quote / executed_qty

        return default_price

    def _normalize_response(self, response: Dict[str, Any], request: OrderRequest) -> Dict[str, Any]:
        """
        Extract key details from raw Binance API response into standardized structure.
        """
        order_id = response.get("orderId") or response.get("algoId")
        status = response.get("status") or response.get("algoStatus", "UNKNOWN")
        orig_qty = float(response.get("origQty") or response.get("quantity") or request.quantity)
        executed_qty = float(response.get("executedQty", 0.0))
        price = float(response.get("price", request.price or 0.0))
        avg_price = self._extract_avg_price(response, default_price=price)

        return {
            "orderId": order_id,
            "symbol": response.get("symbol", request.symbol),
            "side": response.get("side", request.side.value),
            "type": response.get("type") or response.get("orderType") or request.order_type.value,
            "status": status,
            "origQty": orig_qty,
            "executedQty": executed_qty,
            "price": price,
            "avgPrice": avg_price,
            "clientOrderId": response.get("clientOrderId") or response.get("clientAlgoId"),
            "updateTime": response.get("updateTime"),
            "raw_response": response,
        }

    def execute_order(self, request: OrderRequest) -> Dict[str, Any]:
        """
        Execute an OrderRequest on Binance Futures Testnet and return normalized summary.
        """
        # Validate credentials before sending private endpoints
        self.client_wrapper.config.validate_credentials()

        logger.info(
            f"REQUEST: Placing {request.order_type.value} {request.side.value} order for "
            f"{request.quantity} {request.symbol} (Price: {request.price}, StopPrice: {request.stop_price})"
        )

        try:
            client = self.client_wrapper.get_client()

            # Build order kwargs
            kwargs: Dict[str, Any] = {
                "symbol": request.symbol,
                "side": request.side.value,
                "type": request.order_type.value,
                "quantity": request.quantity,
            }

            if request.order_type == OrderType.LIMIT:
                kwargs["type"] = "LIMIT"
                kwargs["price"] = str(request.price)
                kwargs["timeInForce"] = "GTC"

            elif request.order_type == OrderType.STOP_LIMIT:
                kwargs["type"] = "STOP"
                kwargs["price"] = str(request.price)
                kwargs["stopPrice"] = str(request.stop_price)
                kwargs["timeInForce"] = "GTC"

            elif request.order_type == OrderType.MARKET:
                kwargs["type"] = "MARKET"

            # Call Binance Futures API
            logger.debug(f"Sending API payload: {kwargs}")
            raw_response = client.futures_create_order(**kwargs)

            # Normalize output
            normalized = self._normalize_response(raw_response, request)

            logger.info(
                f"RESPONSE: OrderID: {normalized['orderId']} | Status: {normalized['status']} | "
                f"ExecutedQty: {normalized['executedQty']}/{normalized['origQty']} | AvgPrice: {normalized['avgPrice']}"
            )

            return normalized

        except BinanceAPIException as e:
            msg = f"Binance API Error [{e.code}]: {e.message}"
            logger.error(msg, exc_info=True)
            raise BinanceAPIError(message=e.message, code=e.code, response=e.response) from e

        except (BinanceRequestException, requests.exceptions.RequestException) as e:
            msg = f"Network communication error during order placement: {e}"
            logger.error(msg, exc_info=True)
            raise NetworkError(msg) from e

        except Exception as e:
            msg = f"Unexpected error during order placement: {e}"
            logger.error(msg, exc_info=True)
            raise NetworkError(msg) from e

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        """Convenience method to place a MARKET order."""
        req = validate_order_params(symbol=symbol, side=side, order_type="MARKET", quantity=quantity)
        return self.execute_order(req)

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Dict[str, Any]:
        """Convenience method to place a LIMIT order."""
        req = validate_order_params(symbol=symbol, side=side, order_type="LIMIT", quantity=quantity, price=price)
        return self.execute_order(req)

    def place_stop_limit_order(
        self, symbol: str, side: str, quantity: float, price: float, stop_price: float
    ) -> Dict[str, Any]:
        """Convenience method to place a STOP_LIMIT order."""
        req = validate_order_params(
            symbol=symbol,
            side=side,
            order_type="STOP_LIMIT",
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        return self.execute_order(req)
