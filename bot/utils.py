"""
Utility functions for CLI output formatting and visual presentation using rich.
"""

from typing import Any, Dict
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def print_banner() -> None:
    """Print trading bot application header."""
    banner_text = "[bold cyan]Binance Futures Testnet Trading Bot (USDT-M)[/bold cyan]\n" \
                  "[dim]Production-Grade Automated Order Execution Engine[/dim]"
    console.print(Panel(banner_text, border_style="cyan", expand=False))


def print_order_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> None:
    """Print clean formatted summary of outgoing order request."""
    table = Table(title="Order Request Summary", title_style="bold yellow", show_header=True, header_style="bold magenta")
    table.add_column("Parameter", style="cyan")
    table.add_column("Value", style="white")

    table.add_row("Symbol", symbol)
    table.add_row("Side", f"[bold green]{side}[/bold green]" if side == "BUY" else f"[bold red]{side}[/bold red]")
    table.add_row("Order Type", order_type)
    table.add_row("Quantity", str(quantity))

    if price is not None:
        table.add_row("Price", f"${price:,.4f}")
    if stop_price is not None:
        table.add_row("Stop Price", f"${stop_price:,.4f}")

    console.print(table)


def print_order_response_details(details: Dict[str, Any]) -> None:
    """Print clean formatted summary of incoming order API response."""
    table = Table(title="Order Response Details", title_style="bold green", show_header=True, header_style="bold blue")
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="white")

    table.add_row("Order ID", str(details.get("orderId")))
    table.add_row("Status", f"[bold gold1]{details.get('status')}[/bold gold1]")
    table.add_row("Symbol", str(details.get("symbol")))
    table.add_row("Side", str(details.get("side")))
    table.add_row("Type", str(details.get("type")))
    table.add_row("Original Quantity", str(details.get("origQty")))
    table.add_row("Executed Quantity", str(details.get("executedQty")))

    avg_price = details.get("avgPrice", 0.0)
    if avg_price and float(avg_price) > 0:
        table.add_row("Average Price", f"${float(avg_price):,.4f}")
    else:
        limit_price = details.get("price", 0.0)
        table.add_row("Limit Price", f"${float(limit_price):,.4f}" if limit_price else "N/A")

    console.print(table)


def print_success(message: str) -> None:
    """Print success notification panel."""
    console.print(Panel(f"[bold green][SUCCESS][/bold green] {message}", border_style="green", expand=False))


def print_error(message: str, details: str | None = None) -> None:
    """Print error notification panel."""
    content = f"[bold red][ERROR][/bold red] {message}"
    if details:
        content += f"\n[dim red]{details}[/dim red]"
    console.print(Panel(content, border_style="red", expand=False))
