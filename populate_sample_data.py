import os
import random
import datetime
from database import init_db, add_transaction, get_connection
from models import Transaction

def populate():
    """Seeds the database with 6 months of realistic historical data."""
    # Reset DB if exists
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expense.db")
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("Resetting existing database...")
        except PermissionError:
            print("Database file is locked. Clearing table instead...")
            with get_connection() as conn:
                conn.execute("DELETE FROM transactions")
                conn.commit()

    init_db()

    today = datetime.date.today()
    
    # Let's generate data from 5 months ago up to today
    months_to_generate = []
    for i in range(5, -1, -1):
        # Subtract months
        # A simple month subtraction logic
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        months_to_generate.append((year, month))

    print(f"Generating sample data for months: {[f'{y}-{m:02d}' for y, m in months_to_generate]}...")

    # We will introduce a gradual increasing trend in expenses to test linear regression
    # Month 1: Total expense around $1200
    # Month 6: Total expense around $1700
    base_expense_factor = 1.0

    transactions_added = 0

    for idx, (year, month) in enumerate(months_to_generate):
        # Incrementally increase spending factor to simulate inflation/lifestyle inflation
        expense_factor = base_expense_factor + (idx * 0.08) # 8% increase per month
        
        # Monthly Income
        income_transactions = [
            Transaction(None, "income", 3000.0, "Salary", f"{year}-{month:02d}-01", "Monthly Salary payment"),
            Transaction(None, "income", round(random.uniform(400.0, 600.0), 2), "Freelance", f"{year}-{month:02d}-15", "Website Design Project"),
        ]
        
        for t in income_transactions:
            add_transaction(t)
            transactions_added += 1

        # Fixed Bills (always occur early in the month)
        bills = [
            Transaction(None, "expense", round(120.0 * expense_factor, 2), "Bills", f"{year}-{month:02d}-02", "Rent portion / Utility bill"),
            Transaction(None, "expense", round(45.0, 2), "Bills", f"{year}-{month:02d}-05", "Internet Subscription"),
            Transaction(None, "expense", round(60.0 * expense_factor, 2), "Bills", f"{year}-{month:02d}-06", "Electricity bill"),
        ]
        for t in bills:
            add_transaction(t)
            transactions_added += 1

        # Food (multiple small transactions throughout the month)
        food_count = random.randint(8, 12)
        for i in range(food_count):
            day = random.randint(1, 28)
            amount = round(random.uniform(15.0, 45.0) * expense_factor, 2)
            t = Transaction(None, "expense", amount, "Food", f"{year}-{month:02d}-{day:02d}", f"Groceries / Dinner out")
            add_transaction(t)
            transactions_added += 1

        # Travel (commutes, Uber/gas)
        travel_count = random.randint(3, 6)
        for i in range(travel_count):
            day = random.randint(1, 28)
            amount = round(random.uniform(10.0, 30.0) * expense_factor, 2)
            t = Transaction(None, "expense", amount, "Travel", f"{year}-{month:02d}-{day:02d}", f"Gasoline / Uber ride")
            add_transaction(t)
            transactions_added += 1

        # Shopping (1-2 times a month, high variability)
        shopping_count = random.randint(1, 3)
        for i in range(shopping_count):
            day = random.randint(1, 28)
            amount = round(random.uniform(50.0, 180.0) * expense_factor, 2)
            t = Transaction(None, "expense", amount, "Shopping", f"{year}-{month:02d}-{day:02d}", f"Clothing / Electronics purchase")
            add_transaction(t)
            transactions_added += 1

        # Education (online courses, books)
        if random.choice([True, False]):
            day = random.randint(1, 28)
            amount = round(random.uniform(29.99, 99.99), 2)
            t = Transaction(None, "expense", amount, "Education", f"{year}-{month:02d}-{day:02d}", "Online Course / Books")
            add_transaction(t)
            transactions_added += 1

        # Others
        others_count = random.randint(1, 3)
        for i in range(others_count):
            day = random.randint(1, 28)
            amount = round(random.uniform(10.0, 50.0) * expense_factor, 2)
            t = Transaction(None, "expense", amount, "Others", f"{year}-{month:02d}-{day:02d}", "Miscellaneous expense")
            add_transaction(t)
            transactions_added += 1

    print(f"Successfully populated database with {transactions_added} transactions across 6 months!")

if __name__ == "__main__":
    populate()
