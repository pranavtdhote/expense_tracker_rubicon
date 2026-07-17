import sys
import datetime
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich.align import Align
from rich.table import Table

# Import local modules
import database
import models
import utils
import analytics
import predictor
import populate_sample_data

console = Console()

def main_menu():
    """Renders the main menu choice."""
    utils.clear_screen()
    utils.print_header("Smart Expense Tracker")
    
    console.print("[bold cyan]MAIN MENU[/bold cyan]")
    console.print("  [bold green]1.[/bold green] Add Income")
    console.print("  [bold red]2.[/bold red] Add Expense")
    console.print("  [bold blue]3.[/bold blue] View All Transactions")
    console.print("  [bold magenta]4.[/bold magenta] Monthly Summary & AI Insights")
    console.print("  [bold yellow]5.[/bold yellow] Predict Next Month's Expense (AI)")
    console.print("  [bold white]6.[/bold white] Seed Sample Data (6 Months)")
    console.print("  [bold red]7.[/bold red] Exit")
    console.print()
    
    choice = Prompt.ask("Choose an option", choices=["1", "2", "3", "4", "5", "6", "7"], default="4")
    return choice

def add_transaction_flow(tx_type: str):
    """Guided command line flow to add a new transaction."""
    utils.clear_screen()
    utils.print_header(f"Add {tx_type.capitalize()}")
    
    # Prompt Inputs
    amount = utils.prompt_amount(f"Enter amount ($): ")
    category = utils.prompt_category(tx_type)
    date = utils.prompt_date("Enter date (YYYY-MM-DD)", allow_today_default=True)
    description = utils.prompt_string("Enter description / note (optional)", default="None")
    if description == "None":
        description = ""
        
    try:
        t = models.Transaction(
            id=None,
            type=tx_type,
            amount=amount,
            category=category,
            date=date,
            description=description
        )
        tx_id = database.add_transaction(t)
        utils.print_success(f"Successfully added transaction! (ID: {tx_id})")
    except Exception as e:
        utils.print_error(f"Failed to save transaction: {e}")
        
    Prompt.ask("\nPress Enter to return to Main Menu")

def view_transactions_flow():
    """Views all transactions in a clean table, with deletion option."""
    utils.clear_screen()
    utils.print_header("All Transactions")
    
    txs = database.get_all_transactions()
    utils.display_transaction_table(txs, title="All Transaction History")
    
    if txs:
        action = Prompt.ask(
            "Options: [D] Delete a Transaction, [M] Return to Main Menu",
            choices=["d", "m", "D", "M"],
            default="m"
        ).lower()
        
        if action == "d":
            tx_id_str = Prompt.ask("Enter the Transaction ID to delete")
            try:
                tx_id = int(tx_id_str)
                success = database.delete_transaction(tx_id)
                if success:
                    utils.print_success(f"Transaction ID {tx_id} deleted successfully.")
                else:
                    utils.print_error(f"Transaction ID {tx_id} not found.")
            except ValueError:
                utils.print_error("Invalid ID. Must be an integer.")
            Prompt.ask("\nPress Enter to continue")
    else:
        Prompt.ask("\nPress Enter to return to Main Menu")

def monthly_summary_flow():
    """Displays monthly summary, category percentages, and AI suggestions."""
    utils.clear_screen()
    utils.print_header("Monthly Summary & AI Insights")
    
    current_ym = datetime.date.today().strftime("%Y-%m")
    ym = utils.prompt_string("Enter month to analyze (YYYY-MM)", default=current_ym)
    
    # Verify valid month structure
    try:
        datetime.datetime.strptime(ym, "%Y-%m")
    except ValueError:
        utils.print_error("Invalid month format. Please use YYYY-MM (e.g. 2026-07).")
        Prompt.ask("\nPress Enter to return to Main Menu")
        return

    # Calculate metrics
    metrics = analytics.calculate_monthly_metrics(ym)
    
    if metrics["transaction_count"] == 0:
        utils.print_warning(f"No transaction records found for {ym}.")
        Prompt.ask("\nPress Enter to return to Main Menu")
        return
        
    utils.clear_screen()
    utils.print_header(f"Financial Summary - {ym}")
    
    # Financial metrics panel
    savings_style = "bold green" if metrics["savings"] >= 0 else "bold red"
    savings_text = f"[{savings_style}]${metrics['savings']:,.2f}[/{savings_style}]"
    
    summary_panel_text = (
        f"💰 [bold green]Total Income :[/bold green] ${metrics['total_income']:,.2f}\n"
        f"💸 [bold red]Total Expense:[/bold red] ${metrics['total_expense']:,.2f}\n"
        f"⚖️ [bold cyan]Net Savings  :[/bold cyan] {savings_text}"
    )
    console.print(Panel(summary_panel_text, title="Overview", border_style="cyan"))
    console.print()

    # Category breakdowns table
    txs = database.get_monthly_transactions(ym)
    expenses = [t for t in txs if t.type == "expense"]
    
    if expenses:
        table = Table(title="Category-wise Spending", header_style="bold magenta")
        table.add_column("Category", style="cyan")
        table.add_column("Total Spent", justify="right", style="bold red")
        table.add_column("Percentage", justify="right", style="yellow")
        
        for cat, amt in metrics["category_totals"].items():
            pct = metrics["category_percentages"][cat]
            table.add_row(cat, f"${amt:,.2f}", f"{pct:.1f}%")
        console.print(table)
        console.print()
    else:
        utils.print_info("No expenses recorded this month.")
        
    # AI Spending Insights Panel
    suggestions = analytics.get_insights_and_suggestions(ym)
    insights_text = "\n".join([f"• {s}" for s in suggestions])
    
    console.print(Panel(
        insights_text,
        title="🤖 AI Spending Insights & Suggestions",
        border_style="purple",
        title_align="left"
    ))
    console.print()
    
    # Charts Generation prompt
    gen_charts = Confirm.ask("Would you like to generate Matplotlib analysis charts for this month?")
    if gen_charts:
        with console.status("[bold green]Generating charts...") as status:
            pie, trend = analytics.generate_charts(ym)
        
        if pie or trend:
            utils.print_success("Charts successfully generated!")
            if pie:
                console.print(f"  📊 Pie Chart  : [bold underline]{pie}[/bold underline]")
            if trend:
                console.print(f"  📈 Trend Chart: [bold underline]{trend}[/bold underline]")
        else:
            utils.print_error("Failed to generate charts (check historical summaries).")
            
    Prompt.ask("\nPress Enter to return to Main Menu")

def ai_predictor_flow():
    """Predicts next month's expense using Scikit-learn Linear Regression."""
    utils.clear_screen()
    utils.print_header("AI Expense Prediction")
    
    console.print("Analyzing historical trends and training Scikit-learn Linear Regression model...")
    prediction, status_msg, r2 = predictor.predict_next_month_expenses()
    
    if prediction is None:
        utils.print_error(status_msg)
        console.print("\n[bold yellow]Tip:[/bold yellow] Seed the database with sample data (Option 6) to test this module immediately!")
    else:
        # Display Prediction results in a stunning Panel
        pred_text = f"[bold green]${prediction:,.2f}[/bold green]"
        r2_text = f"{r2:.4f}" if r2 is not None else "N/A"
        
        body = (
            f"🔮 [bold]Predicted Next Month's Expense:[/bold] {pred_text}\n\n"
            f"[bold cyan]Model Information:[/bold cyan]\n"
            f"  • Algorithm: [italic]Ordinary Least Squares Linear Regression (Scikit-learn)[/italic]\n"
            f"  • Model Fit (R² Score): [yellow]{r2_text}[/yellow] (closer to 1.0 means better trend alignment)\n"
            f"  • Status: [italic]{status_msg}[/italic]"
        )
        
        console.print(Panel(body, title="Prediction Result", border_style="green"))
        
    Prompt.ask("\nPress Enter to return to Main Menu")

def seed_data_flow():
    """Seeds sample data for demonstration."""
    utils.clear_screen()
    utils.print_header("Seed Database Sample Data")
    
    confirm = Confirm.ask(
        "[bold yellow]Warning:[/bold yellow] This will seed 6 months of historical transactions. "
        "It will overwrite or supplement existing data. Do you want to proceed?"
    )
    
    if confirm:
        try:
            populate_sample_data.populate()
            utils.print_success("Database populated successfully!")
        except Exception as e:
            utils.print_error(f"Error seeding database: {e}")
            
    Prompt.ask("\nPress Enter to return to Main Menu")

def run():
    """Initialize database and start CLI loop."""
    database.init_db()
    
    while True:
        choice = main_menu()
        if choice == "1":
            add_transaction_flow("income")
        elif choice == "2":
            add_transaction_flow("expense")
        elif choice == "3":
            view_transactions_flow()
        elif choice == "4":
            monthly_summary_flow()
        elif choice == "5":
            ai_predictor_flow()
        elif choice == "6":
            seed_data_flow()
        elif choice == "7":
            utils.clear_screen()
            console.print("[bold green]Thank you for using Smart Expense Tracker. Goodbye![/bold green]")
            sys.exit(0)

if __name__ == "__main__":
    run()
