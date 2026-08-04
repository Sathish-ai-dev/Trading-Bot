"""
Input validation module for Binance Futures Trading Bot commands and parameters.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator

from bot.exceptions import ValidationError


class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LIMIT = "STOP_LIMIT"


class OrderRequest(BaseModel):
    """Pydantic model validating order parameters before submission."""

    symbol: str = Field(..., description="Trading pair symbol e.g., BTCUSDT")
    side: OrderSide = Field(..., description="Order side: BUY or SELL")
    order_type: OrderType = Field(..., description="Order type: MARKET, LIMIT, or STOP_LIMIT")
    quantity: float = Field(..., gt=0, description="Order quantity (must be greater than 0)")
    price: Optional[float] = Field(None, gt=0, description="Order price (required for LIMIT and STOP_LIMIT)")
    stop_price: Optional[float] = Field(None, gt=0, description="Stop price (required for STOP_LIMIT)")

    @field_validator("symbol")
    @classmethod
    def validate_symbol(cls, v: str) -> str:
        s = v.strip().upper()
        if not s or not s.isalnum():
            raise ValueError("Symbol must be non-empty alphanumeric string (e.g. BTCUSDT)")
        return s

    @field_validator("side", mode="before")
    @classmethod
    def validate_side(cls, v: str) -> str:
        if isinstance(v, str):
            v_upper = v.strip().upper()
            if v_upper not in (OrderSide.BUY.value, OrderSide.SELL.value):
                raise ValueError(f"Side must be 'BUY' or 'SELL', got '{v}'")
            return v_upper
        return v

    @field_validator("order_type", mode="before")
    @classmethod
    def validate_order_type(cls, v: str) -> str:
        if isinstance(v, str):
            v_upper = v.strip().upper().replace("-", "_")
            if v_upper not in (OrderType.MARKET.value, OrderType.LIMIT.value, OrderType.STOP_LIMIT.value):
                raise ValueError(f"Order type must be MARKET, LIMIT, or STOP_LIMIT, got '{v}'")
            return v_upper
        return v

    def validate_type_requirements(self) -> None:
        """Cross-field validation for specific order types."""
        if self.order_type == OrderType.LIMIT:
            if self.price is None or self.price <= 0:
                raise ValidationError("Price is required and must be > 0 for LIMIT orders.")

        if self.order_type == OrderType.STOP_LIMIT:
            if self.price is None or self.price <= 0:
                raise ValidationError("Price is required and must be > 0 for STOP_LIMIT orders.")
            if self.stop_price is None or self.stop_price <= 0:
                raise ValidationError("Stop price (stop_price) is required and must be > 0 for STOP_LIMIT orders.")


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> OrderRequest:
    """
    Validate CLI parameters and return a validated OrderRequest.
    Raises ValidationError if any parameter is invalid.
    """
    try:
        req = OrderRequest(
            symbol=symbol,
            side=side,  # type: ignore
            order_type=order_type,  # type: ignore
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        req.validate_type_requirements()
        return req
    except ValueError as e:
        raise ValidationError(f"Invalid input parameter: {e}") from e
    except ValidationError:
        raise
    except Exception as e:
        raise ValidationError(f"Input validation error: {e}") from e
