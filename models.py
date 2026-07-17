import datetime
from typing import Optional

EXPENSE_CATEGORIES = {"Food", "Travel", "Shopping", "Education", "Bills", "Others"}
INCOME_CATEGORIES = {"Salary", "Freelance", "Gifts", "Others"}

class Transaction:
    def __init__(
        self,
        id: Optional[int],
        type: str,
        amount: float,
        category: str,
        date: str,
        description: Optional[str] = ""
    ):
        self.id = id
        self.type = type
        self.amount = amount
        self.category = category
        self.date = date
        self.description = description
        
        self.validate()

    def validate(self):
        """Validates the transaction fields and raises ValueError if invalid."""
        if self.type not in ("income", "expense"):
            raise ValueError(f"Invalid transaction type: '{self.type}'. Must be 'income' or 'expense'.")
            
        if not isinstance(self.amount, (int, float)) or self.amount <= 0:
            raise ValueError(f"Amount must be a positive number. Got: {self.amount}")
            
        # Category validation based on type
        if self.type == "expense" and self.category not in EXPENSE_CATEGORIES:
            raise ValueError(
                f"Invalid expense category '{self.category}'. "
                f"Choose from: {', '.join(sorted(EXPENSE_CATEGORIES))}"
            )
        elif self.type == "income" and self.category not in INCOME_CATEGORIES:
            raise ValueError(
                f"Invalid income category '{self.category}'. "
                f"Choose from: {', '.join(sorted(INCOME_CATEGORIES))}"
            )

        # Date validation
        try:
            datetime.datetime.strptime(self.date, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"Invalid date format for '{self.date}'. Must be YYYY-MM-DD.")

    def to_dict(self):
        return {
            "id": self.id,
            "type": self.type,
            "amount": self.amount,
            "category": self.category,
            "date": self.date,
            "description": self.description,
        }

    def __repr__(self):
        return (
            f"Transaction(id={self.id}, type='{self.type}', amount={self.amount}, "
            f"category='{self.category}', date='{self.date}', description='{self.description}')"
        )
