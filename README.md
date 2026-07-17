# AI-Powered Personal Expense Tracker

[![Language](https://img.shields.io/badge/Language-Python-blue.svg)](https://www.python.org/)
[![Database](https://img.shields.io/badge/Database-SQLite-003B57.svg)](https://sqlite.org/)
[![Machine Learning](https://img.shields.io/badge/ML-Scikit--learn-F7931E.svg)](https://scikit-learn.org/)
[![Data Visualization](https://img.shields.io/badge/Charts-Matplotlib-11557c.svg)](https://matplotlib.org/)
[![CLI Styling](https://img.shields.io/badge/CLI-Rich-20B2AA.svg)](https://github.com/Textualize/rich)

A complete, professional command-line application that helps users manage their personal finances, analyze spending distributions, visualize monthly trends, and forecast next month's expenses using a Machine Learning linear regression model.

---

## 🌟 Why This Project Solves a Real-World Problem

Many students and young professionals face difficulty in budgeting, tracking daily transactions, and planning their savings. Without structured visibility, they often overspend in discretionary categories (like shopping or eating out) and struggle to set financial goals. 

This project solves this problem by providing:
1. **Low Friction Logging**: Fast, interactive terminal commands to register income and expenses.
2. **Actionable AI Insights**: Automatic rule-based budgeting advice tailored to the user's spending habits (e.g., alert when food expenses exceed 35% of total spend).
3. **Data Visualizations**: Clear, automatically generated Matplotlib graphs demonstrating exact category distributions and historical trends.
4. **Predictive Budgeting (ML)**: Uses a Scikit-learn Linear Regression model to analyze historical spending habits and project future monthly expenses, letting users take preventive action.

---

## 🛠️ Technologies Used

* **Python 3.8+**: The foundation language.
* **SQLite**: A lightweight, serverless relational database for robust, structured transaction storage.
* **Scikit-learn**: Python's premier machine learning library, used for building and running the OLS linear regression predictor.
* **NumPy**: Powering matrix representations for features and target vectors in regression calculations.
* **Matplotlib**: Used to generate clean, publication-grade analytical visual assets (pie charts and trend graphs).
* **Rich**: For a gorgeous, modern command-line experience including colored panels, tables, styled prompts, and loading indicators.

---

## 📂 Project Structure

```
expense_tracker/
├── main.py                  # Entrypoint. CLI Loop, navigation menus, and form inputs
├── database.py              # SQLite connection, tables initialization, and SQL operations
├── models.py                # OOP Representation of Transaction data classes & validation
├── analytics.py             # Numerical metrics calculations & Matplotlib chart generation
├── predictor.py             # Machine learning wrapper for Scikit-learn Linear Regression
├── utils.py                 # Terminal formatting, styling utilities, and inputs validation
├── populate_sample_data.py  # Utility script to seed 6 months of historical data
├── requirements.txt         # Project package dependencies list
└── expense.db               # SQLite database file (generated automatically)
```

---

## 🚀 Installation & Setup

Follow these steps to run the project locally on your machine.

### 1. Clone the Project
Navigate to your workspace directory:
```bash
cd expense_tracker
```

### 2. Create and Activate a Virtual Environment
It is highly recommended to isolate dependencies using a virtual environment:

**On Windows:**
```powershell
python -m venv .venv
.venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
Install all required libraries using `pip`:
```bash
pip install -r requirements.txt
```

### 4. Seed the Database (Optional but Recommended)
To test the AI prediction models and monthly trend graphs immediately, populate the database with 6 months of realistic historical data:
```bash
python populate_sample_data.py
```

### 5. Run the Application
Start the CLI:
```bash
python main.py
```

---

## 📈 Visualizations & Output Examples

When generating charts through the CLI (**Option 4**), the system automatically outputs two image files in the `charts/` directory:

1. **Category Expense Pie Chart** (`charts/expense_pie_YYYY-MM.png`):
   Visualizes the breakdown of all spending categories for the chosen month.
2. **Income vs Expense Trend Graph** (`charts/income_expense_trend.png`):
   A dual-bar comparison charting monthly income against expenses over the last 6 months, helping users visualize saving patterns.

### CLI Sample Outputs

**AI Prediction Output (Option 5):**
```
┌────────────────────────────────── Prediction Result ──────────────────────────────────┐
│ 🔮 Predicted Next Month's Expense: $1,643.20                                          │
│                                                                                       │
│ Model Information:                                                                    │
│   • Algorithm: Ordinary Least Squares Linear Regression (Scikit-learn)                │
│   • Model Fit (R² Score): 0.9412 (closer to 1.0 means better trend alignment)         │
│   • Status: Success! Model predicts a 4.2% increase in spending compared to last month.│
└───────────────────────────────────────────────────────────────────────────────────────┘
```

**Monthly Summary Table (Option 4):**
```
┌───────────────── Financial Summary - 2026-07 ──────────────────┐
│ 💰 Total Income : $3,450.00                                    │
│ 💸 Total Expense: $1,575.40                                    │
│ ⚖️ Net Savings  : $1,874.60                                    │
└────────────────────────────────────────────────────────────────┘

                  Category-wise Spending                  
  ┌───────────┬─────────────┬────────────┐
  │ Category  │ Total Spent │ Percentage │
  ├───────────┼─────────────┼────────────┤
  │ Food      │     $480.20 │      30.5% │
  │ Bills     │     $225.00 │      14.3% │
  │ Travel    │     $110.00 │       7.0% │
  │ Shopping  │     $620.00 │      39.4% │
  │ Education │     $140.20 │       8.9% │
  └───────────┴─────────────┴────────────┘
```

---

## 🎓 Potential Technical Interview Q&As

If you showcase this project on your resume, be prepared to answer the following questions in interviews:

### Q1: Why did you use Linear Regression instead of a more advanced ML model (like LSTM or ARIMA)?
**A:** Linear regression is the most appropriate starting model (or baseline) for this problem. Given that personal monthly expense data usually has limited data points (e.g., 6 to 24 months of history), complex deep learning models like LSTMs will severely overfit the small dataset. Linear regression is simple, interpretable, and computationally efficient. It effectively extracts the overall slope of expenditure growth or contraction. If seasonality becomes a primary factor (e.g. higher expenses in December), we can upgrade to an ARIMA or SARIMAX time-series model once we collect 2-3 years of data.

### Q2: What happens to your prediction model if the user has less than three months of data?
**A:** In the codebase (`predictor.py`), we implement guardrails. A linear regression requires at least 2 points to draw a line, but 3 is the bare minimum to get any statistical trend. If the database returns `< 3` valid months, the model raises an informative status message and gracefully falls back to calculating the historical simple moving average of monthly expenses. This prevents execution crashes (e.g. `ValueError` inside Scikit-learn) and ensures a reliable user experience.

### Q3: How did you prevent SQL Injection vulnerabilities in your database module?
**A:** We avoided using string formatting or string concatenation to build SQL queries. Instead, we used parameterized queries with placeholder `?` marks in SQLite (e.g., `INSERT INTO transactions (type, amount) VALUES (?, ?)`). This forces the database engine to treat the inputs strictly as literal values rather than executable code, completely neutralizing SQL Injection attacks.

### Q4: Why did you choose SQLite over other database systems like PostgreSQL or MongoDB?
**A:** For a personal desktop/CLI productivity application, SQLite is the ideal choice. It is serverless, zero-configuration, and stores the entire database in a single local file (`expense.db`), making it extremely portable. Setting up a full PostgreSQL server for a simple CLI tool would add unnecessary administrative overhead for the user. MongoDB was avoided because financial transaction data is highly structured and relational; SQLite allows us to enforce data integrity constraints (e.g., `CHECK(amount > 0)` and foreign keys) natively.

---

## 🔮 Future Improvements Roadmap

To expand this project further (e.g., for a hackathon or advanced portfolio piece):
1. **Multi-User Authentication**: Add a `users` table with hashed passwords (using `bcrypt`) to allow multiple users to log in securely.
2. **Budget Limits**: Allow users to set a maximum monthly cap per category and receive push alerts or bold console warnings when approaching 90% of that budget.
3. **Advanced Time Series Analysis**: Implement `statsmodels` ARIMA or Prophet for multi-month budgeting forecasts capturing seasonal spikes.
4. **Interactive Dashboard**: Build a web front-end using Streamlit or FastAPI + React to display the charts interactively instead of static PNGs.
