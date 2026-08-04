"""
CLI module for Binance Futures Trading Bot built with Typer.
"""

from typing import Optional
import typer
from rich.console import Console

from bot.client import BinanceFuturesClient
from bot.config import Config
from bot.exceptions import ConfigurationError, TradingBotError, ValidationError
from bot.logging_config import logger
from bot.orders import OrderManager
from bot.utils import (
    print_banner,
    print_error,
    print_order_request_summary,
    print_order_response_details,
    print_success,
)
from bot.validators import validate_order_params

app = typer.Typer(
    name="trading_bot",
    help="CLI application for placing orders on Binance Futures Testnet (USDT-M)",
    add_completion=False,
)
console = Console()


@app.callback(invoke_without_command=True)
def main_callback(ctx: typer.Context):
    """Entry callback displaying banner when running app without subcommands."""
    if ctx.invoked_subcommand is None:
        print_banner()
        console.print("[yellow]Use --help to see available commands and subcommands.[/yellow]\n")
        console.print("Examples:")
        console.print("  [cyan]python main.py market --symbol BTCUSDT --side BUY --quantity 0.01[/cyan]")
        console.print("  [cyan]python main.py limit --symbol BTCUSDT --side SELL --quantity 0.01 --price 100000[/cyan]")
        console.print("  [cyan]python main.py ping[/cyan]")


@app.command("ping")
def ping_cmd():
    """
    Ping Binance Futures Testnet server to test connectivity.
    """
    print_banner()
    console.print("[cyan]Pinging Binance Futures Testnet (https://testnet.binancefuture.com)...[/cyan]")
    try:
        client = BinanceFuturesClient()
        if client.ping():
            server_time = client.get_server_time()
            print_success(f"Binance Futures Testnet is online! Server time: {server_time.get('serverTime')}")
    except TradingBotError as e:
        print_error(e.message)
        logger.error(f"Ping command failed: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("market")
def market_order_cmd(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading symbol (e.g. BTCUSDT)"),
    side: str = typer.Option(..., "--side", "-d", help="Order side: BUY or SELL"),
    quantity: float = typer.Option(..., "--quantity", "-q", help="Order quantity"),
):
    """
    Place a MARKET order on Binance Futures Testnet.
    """
    print_banner()

    try:
        # Validate CLI parameters
        req = validate_order_params(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity,
        )

        print_order_request_summary(
            symbol=req.symbol,
            side=req.side.value,
            order_type=req.order_type.value,
            quantity=req.quantity,
        )

        # Execute Order
        manager = OrderManager()
        result = manager.execute_order(req)

        print_order_response_details(result)
        print_success(f"MARKET order {result.get('orderId')} placed successfully!")

    except ValidationError as e:
        print_error("Validation Error", str(e))
        logger.warning(f"Validation failed for market order command: {e}")
        raise typer.Exit(code=1)
    except ConfigurationError as e:
        print_error("Configuration Error", str(e))
        logger.error(f"Configuration error: {e}")
        raise typer.Exit(code=1)
    except TradingBotError as e:
        print_error("Order Placement Failed", str(e))
        logger.error(f"Market order placement failed: {e}")
        raise typer.Exit(code=1)
    except Exception as e:
        print_error("Unexpected Failure", str(e))
        logger.error(f"Unexpected error in market order command: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("limit")
def limit_order_cmd(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading symbol (e.g. BTCUSDT)"),
    side: str = typer.Option(..., "--side", "-d", help="Order side: BUY or SELL"),
    quantity: float = typer.Option(..., "--quantity", "-q", help="Order quantity"),
    price: float = typer.Option(..., "--price", "-p", help="Limit price (required)"),
):
    """
    Place a LIMIT order on Binance Futures Testnet.
    """
    print_banner()

    try:
        # Validate CLI parameters
        req = validate_order_params(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price,
        )

        print_order_request_summary(
            symbol=req.symbol,
            side=req.side.value,
            order_type=req.order_type.value,
            quantity=req.quantity,
            price=req.price,
        )

        # Execute Order
        manager = OrderManager()
        result = manager.execute_order(req)

        print_order_response_details(result)
        print_success(f"LIMIT order {result.get('orderId')} placed successfully!")

    except ValidationError as e:
        print_error("Validation Error", str(e))
        logger.warning(f"Validation failed for limit order command: {e}")
        raise typer.Exit(code=1)
    except ConfigurationError as e:
        print_error("Configuration Error", str(e))
        logger.error(f"Configuration error: {e}")
        raise typer.Exit(code=1)
    except TradingBotError as e:
        print_error("Order Placement Failed", str(e))
        logger.error(f"Limit order placement failed: {e}")
        raise typer.Exit(code=1)
    except Exception as e:
        print_error("Unexpected Failure", str(e))
        logger.error(f"Unexpected error in limit order command: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("stop-limit")
def stop_limit_order_cmd(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading symbol (e.g. BTCUSDT)"),
    side: str = typer.Option(..., "--side", "-d", help="Order side: BUY or SELL"),
    quantity: float = typer.Option(..., "--quantity", "-q", help="Order quantity"),
    price: float = typer.Option(..., "--price", "-p", help="Limit price"),
    stop_price: float = typer.Option(..., "--stop-price", "-sp", help="Stop trigger price"),
):
    """
    Place a STOP_LIMIT order on Binance Futures Testnet (Bonus Order Type).
    """
    print_banner()

    try:
        # Validate CLI parameters
        req = validate_order_params(
            symbol=symbol,
            side=side,
            order_type="STOP_LIMIT",
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )

        print_order_request_summary(
            symbol=req.symbol,
            side=req.side.value,
            order_type=req.order_type.value,
            quantity=req.quantity,
            price=req.price,
            stop_price=req.stop_price,
        )

        # Execute Order
        manager = OrderManager()
        result = manager.execute_order(req)

        print_order_response_details(result)
        print_success(f"STOP_LIMIT order {result.get('orderId')} placed successfully!")

    except ValidationError as e:
        print_error("Validation Error", str(e))
        logger.warning(f"Validation failed for stop-limit order command: {e}")
        raise typer.Exit(code=1)
    except ConfigurationError as e:
        print_error("Configuration Error", str(e))
        logger.error(f"Configuration error: {e}")
        raise typer.Exit(code=1)
    except TradingBotError as e:
        print_error("Order Placement Failed", str(e))
        logger.error(f"Stop-limit order placement failed: {e}")
        raise typer.Exit(code=1)
    except Exception as e:
        print_error("Unexpected Failure", str(e))
        logger.error(f"Unexpected error in stop-limit order command: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("order")
def generic_order_cmd(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading symbol (e.g. BTCUSDT)"),
    side: str = typer.Option(..., "--side", "-d", help="Order side: BUY or SELL"),
    type: str = typer.Option(..., "--type", "-t", help="Order type: MARKET, LIMIT, STOP_LIMIT"),
    quantity: float = typer.Option(..., "--quantity", "-q", help="Order quantity"),
    price: Optional[float] = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT & STOP_LIMIT)"),
    stop_price: Optional[float] = typer.Option(None, "--stop-price", "-sp", help="Stop trigger price (required for STOP_LIMIT)"),
):
    """
    Generic command to place MARKET, LIMIT, or STOP_LIMIT orders.
    """
    print_banner()

    try:
        req = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )

        print_order_request_summary(
            symbol=req.symbol,
            side=req.side.value,
            order_type=req.order_type.value,
            quantity=req.quantity,
            price=req.price,
            stop_price=req.stop_price,
        )

        manager = OrderManager()
        result = manager.execute_order(req)

        print_order_response_details(result)
        print_success(f"{req.order_type.value} order {result.get('orderId')} placed successfully!")

    except ValidationError as e:
        print_error("Validation Error", str(e))
        logger.warning(f"Validation failed for generic order command: {e}")
        raise typer.Exit(code=1)
    except ConfigurationError as e:
        print_error("Configuration Error", str(e))
        logger.error(f"Configuration error: {e}")
        raise typer.Exit(code=1)
    except TradingBotError as e:
        print_error("Order Placement Failed", str(e))
        logger.error(f"Generic order placement failed: {e}")
        raise typer.Exit(code=1)
    except Exception as e:
        print_error("Unexpected Failure", str(e))
        logger.error(f"Unexpected error in generic order command: {e}", exc_info=True)
        raise typer.Exit(code=1)


@app.command("web")
def web_server_cmd(
    host: str = typer.Option("127.0.0.1", "--host", "-h", help="Server host IP"),
    port: int = typer.Option(8000, "--port", "-p", help="Server port number"),
):
    """
    Launch Web Application Dashboard and REST API server.
    """
    print_banner()
    console.print(f"[bold cyan]Launching Web Dashboard on http://{host}:{port}...[/bold cyan]")
    try:
        from server import start_server
        start_server(host=host, port=port)
    except Exception as e:
        print_error("Failed to start Web UI server", str(e))
        logger.error(f"Web server failed: {e}", exc_info=True)
        raise typer.Exit(code=1)
