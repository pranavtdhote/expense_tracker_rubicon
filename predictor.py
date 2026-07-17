import numpy as np
from typing import Dict, Tuple, Optional
from sklearn.linear_model import LinearRegression
from database import get_all_monthly_summaries

def predict_next_month_expenses() -> Tuple[Optional[float], Optional[str], Optional[float]]:
    """
    Predicts the next month's expense using a simple Linear Regression model
    on monthly historical expense data.
    
    Returns:
        Tuple: (predicted_amount, status_message, r2_score)
    """
    summaries = get_all_monthly_summaries()
    
    # Filter out months that have no transactions at all (e.g. only zeros)
    valid_summaries = [s for s in summaries if s["expense"] > 0 or s["income"] > 0]
    
    n_months = len(valid_summaries)
    
    if n_months < 3:
        # Fallback to simple average if we have some data, otherwise return None
        if n_months > 0:
            expenses = [s["expense"] for s in valid_summaries]
            avg_expense = sum(expenses) / len(expenses)
            return (
                avg_expense,
                f"Insufficient historical data ({n_months}/3 months). "
                f"Prediction fell back to historical average of past months.",
                0.0
            )
        else:
            return (
                None,
                "No transaction history available. Add some expenses first!",
                None
            )

    # Prepare historical data
    # X is the list of chronological month indexes: [[0], [1], [2], ...]
    X = np.array(list(range(n_months))).reshape(-1, 1)
    # y is the list of total monthly expenses
    y = np.array([s["expense"] for s in valid_summaries])
    
    # Fit Linear Regression Model
    model = LinearRegression()
    model.fit(X, y)
    
    # Calculate R-squared score to check model fit quality
    # R2 ranges from -inf to 1. Higher is better fit.
    r2 = model.score(X, y)
    
    # Predict the next month (index = n_months)
    next_month_idx = np.array([[n_months]])
    prediction = model.predict(next_month_idx)[0]
    
    # Handle edge case where negative prediction happens due to a steep downward slope
    if prediction < 0:
        prediction = 0.0
        return (
            prediction,
            "Success (Predicted value hit negative due to steep downward trend. Clipped to $0.00).",
            r2
        )
        
    # Generate prediction insight relative to the last recorded month
    last_month_expense = y[-1]
    diff = prediction - last_month_expense
    percent_change = (diff / last_month_expense * 100) if last_month_expense > 0 else 0.0
    
    trend_direction = "increase" if diff > 0 else "decrease"
    status_msg = (
        f"Success! Model predicts a {abs(percent_change):.1f}% {trend_direction} "
        f"in spending compared to the last recorded month (${last_month_expense:,.2f})."
    )
    
    return prediction, status_msg, r2
