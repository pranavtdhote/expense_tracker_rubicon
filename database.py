import os
import sqlite3
from typing import List, Optional
from models import Transaction

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expense.db")

def get_connection():
    """Returns a connection to the SQLite database with row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema if tables do not exist."""
    query = """
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
        amount REAL NOT NULL CHECK(amount > 0),
        category TEXT NOT NULL,
        date TEXT NOT NULL,
        description TEXT
    );
    """
    with get_connection() as conn:
        conn.execute(query)
        conn.commit()

def add_transaction(t: Transaction) -> int:
    """Adds a transaction to the database and returns the generated ID."""
    query = """
    INSERT INTO transactions (type, amount, category, date, description)
    VALUES (?, ?, ?, ?, ?)
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (t.type, t.amount, t.category, t.date, t.description))
        conn.commit()
        return cursor.lastrowid

def delete_transaction(tx_id: int) -> bool:
    """Deletes a transaction by ID. Returns True if successful, False otherwise."""
    query = "DELETE FROM transactions WHERE id = ?"
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (tx_id,))
        conn.commit()
        return cursor.rowcount > 0

def get_all_transactions() -> List[Transaction]:
    """Retrieves all transactions from the database sorted by date descending."""
    query = "SELECT id, type, amount, category, date, description FROM transactions ORDER BY date DESC, id DESC"
    transactions = []
    with get_connection() as conn:
        cursor = conn.cursor()
        for row in cursor.execute(query):
            transactions.append(
                Transaction(
                    id=row["id"],
                    type=row["type"],
                    amount=row["amount"],
                    category=row["category"],
                    date=row["date"],
                    description=row["description"],
                )
            )
    return transactions

def get_monthly_transactions(year_month: str) -> List[Transaction]:
    """Retrieves transactions for a specific month (format YYYY-MM) sorted by date ascending."""
    query = """
    SELECT id, type, amount, category, date, description 
    FROM transactions 
    WHERE strftime('%Y-%m', date) = ?
    ORDER BY date ASC, id ASC
    """
    transactions = []
    with get_connection() as conn:
        cursor = conn.cursor()
        for row in cursor.execute(query, (year_month,)):
            transactions.append(
                Transaction(
                    id=row["id"],
                    type=row["type"],
                    amount=row["amount"],
                    category=row["category"],
                    date=row["date"],
                    description=row["description"],
                )
            )
    return transactions

def get_all_monthly_summaries() -> List[dict]:
    """
    Aggregates total income and total expenses grouped by month.
    Used for analytics and comparisons.
    Returns:
        List of dicts: [{'month': 'YYYY-MM', 'income': 100.0, 'expense': 50.0}, ...]
    """
    query = """
    SELECT 
        strftime('%Y-%m', date) AS month,
        SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) AS total_income,
        SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) AS total_expense
    FROM transactions
    GROUP BY month
    ORDER BY month ASC
    """
    summaries = []
    with get_connection() as conn:
        cursor = conn.cursor()
        for row in cursor.execute(query):
            summaries.append({
                "month": row["month"],
                "income": row["total_income"] or 0.0,
                "expense": row["total_expense"] or 0.0
            })
    return summaries
