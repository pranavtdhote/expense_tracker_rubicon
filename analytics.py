import os
import matplotlib
# Use the 'Agg' backend to avoid GUI window popup issues on CLI
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple, Optional
from models import Transaction
from database import get_monthly_transactions, get_all_monthly_summaries

CHARTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")

def calculate_monthly_metrics(year_month: str) -> Dict:
    """
    Calculates key financial metrics for a specific month (YYYY-MM).
    Returns:
        Dict: containing totals, savings, category breakdowns, and percentages.
    """
    txs = get_monthly_transactions(year_month)
    
    total_income = sum(t.amount for t in txs if t.type == "income")
    total_expense = sum(t.amount for t in txs if t.type == "expense")
    savings = total_income - total_expense
    
    # Calculate category breakdowns for expenses
    category_totals = {}
    for t in txs:
        if t.type == "expense":
            category_totals[t.category] = category_totals.get(t.category, 0.0) + t.amount
            
    # Calculate category percentages
    category_percentages = {}
    for cat, amt in category_totals.items():
        category_percentages[cat] = (amt / total_expense * 100) if total_expense > 0 else 0.0

    return {
        "year_month": year_month,
        "total_income": total_income,
        "total_expense": total_expense,
        "savings": savings,
        "category_totals": category_totals,
        "category_percentages": category_percentages,
        "transaction_count": len(txs)
    }

def get_insights_and_suggestions(year_month: str) -> List[str]:
    """
    Generates personalized suggestions and alerts based on current month
    spending patterns and comparison to the previous month.
    """
    suggestions = []
    metrics = calculate_monthly_metrics(year_month)
    total_expense = metrics["total_expense"]
    total_income = metrics["total_income"]
    
    if metrics["transaction_count"] == 0:
        return ["No transactions found for this month to generate insights."]

    # 1. Budget Alerts based on Income
    if total_income > 0:
        savings_rate = (metrics["savings"] / total_income) * 100
        if savings_rate < 0:
            suggestions.append(
                f"[bold red]Alert:[/bold red] You spent [bold red]${abs(metrics['savings']):,.2f}[/bold red] "
                f"more than your income this month! You are currently running a deficit."
            )
        elif savings_rate < 15:
            suggestions.append(
                f"Your savings rate is [bold yellow]{savings_rate:.1f}%[/bold yellow] of your income. "
                "Try to budget to reach a recommended 20% savings rate."
            )
        else:
            suggestions.append(
                f"Great job! You saved [bold green]{savings_rate:.1f}%[/bold green] of your income this month."
            )
    else:
        if total_expense > 0:
            suggestions.append("[bold yellow]Note:[/bold yellow] No income recorded this month to compare against spending.")

    # 2. Category-Specific Warnings
    cat_pcts = metrics["category_percentages"]
    
    # Check food percentage (alert if > 35%)
    food_pct = cat_pcts.get("Food", 0.0)
    if food_pct > 35:
        suggestions.append(
            f"You spent [bold red]{food_pct:.1f}%[/bold red] of your money on food. "
            "Consider cooking at home more often to reduce restaurant costs."
        )

    # Check shopping percentage (alert if > 20%)
    shopping_pct = cat_pcts.get("Shopping", 0.0)
    if shopping_pct > 20:
        suggestions.append(
            f"Shopping accounts for [bold red]{shopping_pct:.1f}%[/bold red] of your monthly expenses. "
            "Consider delaying non-essential purchases."
        )
        
    # Check bills percentage (warning if > 50%)
    bills_pct = cat_pcts.get("Bills", 0.0)
    if bills_pct > 50:
        suggestions.append(
            f"Bills consumed [bold yellow]{bills_pct:.1f}%[/bold yellow] of your total spend. "
            "Look for subscriptions you can cancel or ways to optimize utility usage."
        )

    # 3. Month-over-Month Comparison
    all_summaries = get_all_monthly_summaries()
    # Find current month index
    curr_idx = -1
    for idx, s in enumerate(all_summaries):
        if s["month"] == year_month:
            curr_idx = idx
            break
            
    if curr_idx > 0:
        prev_month_summary = all_summaries[curr_idx - 1]
        prev_month_name = prev_month_summary["month"]
        prev_expense = prev_month_summary["expense"]
        
        if prev_expense > 0:
            change_pct = ((total_expense - prev_expense) / prev_expense) * 100
            if change_pct > 15:
                suggestions.append(
                    f"Your spending has increased by [bold red]{change_pct:.1f}%[/bold red] "
                    f"compared to last month ({prev_month_name})."
                )
            elif change_pct < -10:
                suggestions.append(
                    f"Excellent! Your spending has decreased by [bold green]{abs(change_pct):.1f}%[/bold green] "
                    f"compared to last month ({prev_month_name})."
                )
            else:
                suggestions.append(
                    f"Your spending is stable (changed by [bold cyan]{change_pct:+.1f}%[/bold cyan] "
                    f"relative to {prev_month_name})."
                )
    
    return suggestions

def generate_charts(year_month: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Generates Matplotlib charts for analysis.
    1. Pie chart of current month category-wise expenses.
    2. Bar chart of multi-month spending trend (if data exists).
    
    Returns:
        Tuple: (pie_chart_path, trend_chart_path)
    """
    metrics = calculate_monthly_metrics(year_month)
    category_totals = metrics["category_totals"]
    
    if not os.path.exists(CHARTS_DIR):
        os.makedirs(CHARTS_DIR)
        
    pie_path = None
    trend_path = None

    # 1. Category Pie Chart
    if category_totals:
        plt.figure(figsize=(7, 7))
        labels = list(category_totals.keys())
        sizes = list(category_totals.values())
        
        # Elegant color palette
        colors = ["#ff9999","#66b3ff","#99ff99","#ffcc99","#c2c2f0","#ffb3e6"]
        
        plt.pie(
            sizes, 
            labels=labels, 
            autopct="%1.1f%%", 
            startangle=140, 
            colors=colors[:len(labels)],
            wedgeprops={"edgecolor": "white", "linewidth": 1.5}
        )
        plt.title(f"Expense Breakdown - {year_month}", fontsize=14, fontweight="bold", pad=20)
        plt.tight_layout()
        pie_path = os.path.join(CHARTS_DIR, f"expense_pie_{year_month}.png")
        plt.savefig(pie_path, dpi=150)
        plt.close()

    # 2. Multi-Month Trend Chart
    summaries = get_all_monthly_summaries()
    if len(summaries) >= 2:
        months = [s["month"] for s in summaries]
        incomes = [s["income"] for s in summaries]
        expenses = [s["expense"] for s in summaries]
        
        plt.figure(figsize=(10, 5))
        x_indices = range(len(months))
        
        plt.bar([x - 0.2 for x in x_indices], incomes, width=0.4, label="Income", color="#4CAF50", align="center")
        plt.bar([x + 0.2 for x in x_indices], expenses, width=0.4, label="Expense", color="#F44336", align="center")
        
        plt.xlabel("Month", fontweight="bold")
        plt.ylabel("Amount ($)", fontweight="bold")
        plt.title("Income vs Expense Trend", fontsize=14, fontweight="bold")
        plt.xticks(x_indices, months, rotation=15)
        plt.grid(axis="y", linestyle="--", alpha=0.5)
        plt.legend()
        plt.tight_layout()
        trend_path = os.path.join(CHARTS_DIR, "income_expense_trend.png")
        plt.savefig(trend_path, dpi=150)
        plt.close()

    return pie_path, trend_path
