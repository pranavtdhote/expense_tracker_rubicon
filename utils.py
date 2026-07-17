import os
import re
import datetime
from typing import List, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from models import Transaction, EXPENSE_CATEGORIES, INCOME_CATEGORIES

console = Console()

def clear_screen():
    """Clears the console screen."""
    os.system("cls" if os.name == "nt" else "clear")

def print_header(title: str):
    """Prints a styled banner title."""
    panel = Panel(
        Text(title, justify="center", style="bold cyan"),
        subtitle="AI Spending Insights & Analytics",
        subtitle_align="right",
        border_style="bright_blue",
    )
    console.print(panel)
    console.print()

def print_success(msg: str):
    console.print(f"[bold green]✔[/bold green] {msg}")

def print_error(msg: str):
    console.print(f"[bold red]✘ Error:[/bold red] {msg}")

def print_warning(msg: str):
    console.print(f"[bold yellow]⚠ Warning:[/bold yellow] {msg}")

def print_info(msg: str):
    console.print(f"[bold blue]ℹ[/bold blue] {msg}")

def display_transaction_table(transactions: List[Transaction], title: str = "Transactions"):
    """Displays a list of transactions in a formatted Rich table."""
    if not transactions:
        print_info("No transactions found.")
        return

    table = Table(title=title, title_style="bold magenta", header_style="bold blue")
    table.add_column("ID", justify="right", style="cyan")
    table.add_column("Date", justify="center", style="green")
    table.add_column("Type", justify="center")
    table.add_column("Category", justify="left")
    table.add_column("Amount", justify="right", style="bold")
    table.add_column("Description", justify="left", style="italic")

    for t in transactions:
        type_style = "bold green" if t.type == "income" else "bold red"
        type_text = f"[{type_style}]{t.type.upper()}[/{type_style}]"
        
        amount_style = "green" if t.type == "income" else "red"
        amount_text = f"[{amount_style}]${t.amount:,.2f}[/{amount_style}]"

        table.add_row(
            str(t.id),
            t.date,
            type_text,
            t.category,
            amount_text,
            t.description or "-"
        )
    
    console.print(table)
    console.print()

def prompt_string(prompt: str, default: Optional[str] = None) -> str:
    """Prompts the user for a string input, validating it is not empty."""
    while True:
        default_str = f" [{default}]" if default else ""
        try:
            val = input(f"{prompt}{default_str}: ").strip()
            if not val and default is not None:
                return default
            if val:
                return val
            print_error("Input cannot be empty.")
        except (KeyboardInterrupt, EOFError):
            print()
            raise SystemExit

def prompt_amount(prompt: str) -> float:
    """Prompts the user for a valid positive transaction amount."""
    while True:
        try:
            val = input(prompt).strip()
            amount = float(val)
            if amount <= 0:
                print_error("Amount must be a positive number greater than 0.")
                continue
            return amount
        except ValueError:
            print_error("Invalid amount. Please enter a valid number (e.g. 45.50).")
        except (KeyboardInterrupt, EOFError):
            print()
            raise SystemExit

def prompt_date(prompt: str, allow_today_default: bool = True) -> str:
    """Prompts the user for a date in YYYY-MM-DD format, defaulting to today."""
    today = datetime.date.today().strftime("%Y-%m-%d")
    while True:
        default_suffix = f" (default: {today})" if allow_today_default else ""
        try:
            val = input(f"{prompt}{default_suffix}: ").strip()
            if not val and allow_today_default:
                return today
            # Validate format
            datetime.datetime.strptime(val, "%Y-%m-%d")
            return val
        except ValueError:
            print_error("Invalid date format. Please use YYYY-MM-DD.")
        except (KeyboardInterrupt, EOFError):
            print()
            raise SystemExit

def prompt_category(tx_type: str) -> str:
    """Displays category choices to the user and gets a valid selection."""
    categories = list(INCOME_CATEGORIES if tx_type == "income" else EXPENSE_CATEGORIES)
    categories.sort()

    console.print(f"\n[bold yellow]Select a category for this {tx_type}:[/bold yellow]")
    for idx, cat in enumerate(categories, 1):
        console.print(f"  {idx}. {cat}")

    while True:
        try:
            choice = input(f"Enter choice (1-{len(categories)}): ").strip()
            idx = int(choice) - 1
            if 0 <= idx < len(categories):
                return categories[idx]
            print_error(f"Please select a number between 1 and {len(categories)}.")
        except ValueError:
            print_error("Invalid input. Please enter a number.")
        except (KeyboardInterrupt, EOFError):
            print()
            raise SystemExit
