from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

def _load(name):
    return pd.read_csv(DATA / name)

def customer_lookup(customer_id: str):
    df = _load("customers.csv")
    row = df[df.customer_id.str.upper() == customer_id.strip().upper()]
    return None if row.empty else row.iloc[0].to_dict()

def transaction_summary(customer_id: str, limit: int = 5):
    df = _load("transactions.csv")
    rows = df[df.customer_id.str.upper() == customer_id.strip().upper()]
    rows = rows.sort_values("transaction_date", ascending=False).head(limit)
    return rows.to_dict(orient="records")

def loan_eligibility(customer_id: str, loan_type: str = "Personal Loan"):
    customer = customer_lookup(customer_id)
    if not customer:
        return {"error": "Customer ID not found in the synthetic dataset."}
    products = _load("loan_products.csv")
    matches = products[products.loan_type.str.lower() == loan_type.lower()]
    if matches.empty:
        return {"error": "Loan product not found. Available: Personal Loan, Home Loan, Auto Loan, Education Loan."}
    product = matches.iloc[0].to_dict()
    income = float(customer["monthly_income_inr"])
    eligible = income >= float(product["minimum_monthly_income_inr"])
    return {
        "customer_id": customer_id.upper(),
        "loan_type": loan_type,
        "monthly_income_inr": income,
        "minimum_monthly_income_inr": int(product["minimum_monthly_income_inr"]),
        "illustrative_rate_percent": float(product["annual_interest_rate_percent"]),
        "income_guideline_met": eligible,
        "note": "This is only a simplified demo guideline, not an actual credit decision."
    }

def suspicious_transaction_flags(customer_id: str):
    df = _load("transactions.csv")
    rows = df[df.customer_id.str.upper() == customer_id.strip().upper()].copy()
    # Educational heuristic only; not a fraud model.
    flagged = rows[(rows.amount_inr >= 8000) & (rows.transaction_type == "DEBIT")]
    return {
        "customer_id": customer_id.upper(),
        "flagged_count": int(len(flagged)),
        "flagged_transactions": flagged.to_dict(orient="records"),
        "warning": "Rule-based demo flags are not proof of fraud. Verify concerns through official bank channels."
    }
