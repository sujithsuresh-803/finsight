import pandas as pd
import re
from config import CATEGORIES, ANOMALY_THRESHOLD


def load_transactions(file):
    """
    Accepts a CSV file upload from Streamlit
    Returns a cleaned, standardised DataFrame
    """
    df = pd.read_csv(file)

    # Normalise column names — lowercase, strip spaces
    df.columns = df.columns.str.lower().str.strip()

    # Try to find the date column
    date_cols = [c for c in df.columns if any(
        x in c for x in ['date', 'time', 'day']
    )]
    if date_cols:
        df = df.rename(columns={date_cols[0]: 'date'})
        df['date'] = pd.to_datetime(df['date'], infer_datetime_format=True, errors='coerce')

    # Try to find amount column
    amount_cols = [c for c in df.columns if any(
        x in c for x in ['amount', 'debit', 'credit', 'value', 'sum', 'inr', 'rs']
    )]
    if amount_cols:
        df = df.rename(columns={amount_cols[0]: 'amount'})
        # Clean amount — remove currency symbols, commas
        df['amount'] = df['amount'].astype(str).str.replace(
            r'[₹$£,\s]', '', regex=True
        ).str.replace('(', '-', regex=False).str.replace(')', '', regex=False)
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce')

    # Try to find description column
    desc_cols = [c for c in df.columns if any(
        x in c for x in ['desc', 'narration', 'particulars', 'details', 'merchant', 'name', 'remarks']
    )]
    if desc_cols:
        df = df.rename(columns={desc_cols[0]: 'description'})

    # Drop rows with no amount
    df = df.dropna(subset=['amount'])

    # Separate debits and credits
    df['type'] = df['amount'].apply(lambda x: 'Credit' if x > 0 else 'Debit')
    df['amount_abs'] = df['amount'].abs()

    # Add month column for grouping
    if 'date' in df.columns:
        df['month'] = df['date'].dt.to_period('M').astype(str)
        df['week'] = df['date'].dt.isocalendar().week.astype(str)
        df['day_of_week'] = df['date'].dt.day_name()

    # Add empty category column — will be filled by AI
    df['category'] = 'Uncategorised'

    return df


def apply_categories(df, categories_json):
    """
    Takes the AI categorisation output (list of dicts)
    Applies categories back to the dataframe
    """
    for item in categories_json:
        idx = item.get('id')
        cat = item.get('category', 'Other')
        if idx is not None and idx < len(df):
            df.at[idx, 'category'] = cat
    return df


def calculate_summary(df):
    """
    Returns a dict of key financial metrics
    """
    debits = df[df['type'] == 'Debit']
    credits = df[df['type'] == 'Credit']

    total_spent = debits['amount_abs'].sum()
    total_income = credits['amount_abs'].sum()
    net = total_income - total_spent
    savings_rate = (net / total_income * 100) if total_income > 0 else 0

    # Spending by category
    category_spend = debits.groupby('category')['amount_abs'].sum().sort_values(ascending=False)

    # Top merchant if description exists
    top_merchant = None
    if 'description' in df.columns:
        top_merchant = debits.groupby('description')['amount_abs'].sum().idxmax()

    # Daily average spend
    if 'date' in df.columns:
        days = (df['date'].max() - df['date'].min()).days or 1
        daily_avg = total_spent / days
    else:
        daily_avg = 0

    return {
        'total_spent': round(total_spent, 2),
        'total_income': round(total_income, 2),
        'net': round(net, 2),
        'savings_rate': round(savings_rate, 1),
        'category_spend': category_spend,
        'top_merchant': top_merchant,
        'daily_avg': round(daily_avg, 2),
        'transaction_count': len(df),
        'debit_count': len(debits),
        'credit_count': len(credits)
    }


def detect_anomalies(df):
    """
    Rule-based anomaly detection
    Flags: duplicate charges, spending spikes, new subscriptions
    Returns a list of anomaly dicts
    """
    anomalies = []
    debits = df[df['type'] == 'Debit'].copy()

    # 1 — Duplicate charges
    # Same description + same amount appearing more than once
    if 'description' in debits.columns:
        dupes = debits.groupby(['description', 'amount_abs']).size().reset_index(name='count')
        dupes = dupes[dupes['count'] > 1]
        for _, row in dupes.iterrows():
            anomalies.append({
                'type': 'Duplicate Charge',
                'severity': 'High',
                'description': f"'{row['description']}' charged ₹{row['amount_abs']:.0f} appears {row['count']} times",
                'icon': '🔴'
            })

    # 2 — Category spending spike vs personal average
    if 'category' in debits.columns and 'month' in debits.columns:
        monthly_cat = debits.groupby(['month', 'category'])['amount_abs'].sum().reset_index()
        avg_by_cat = monthly_cat.groupby('category')['amount_abs'].mean()
        latest_month = monthly_cat['month'].max()
        latest = monthly_cat[monthly_cat['month'] == latest_month]

        for _, row in latest.iterrows():
            avg = avg_by_cat.get(row['category'], 0)
            if avg > 0 and row['amount_abs'] > avg * (1 + ANOMALY_THRESHOLD):
                pct = ((row['amount_abs'] - avg) / avg * 100)
                anomalies.append({
                    'type': 'Spending Spike',
                    'severity': 'Medium',
                    'description': f"{row['category']} spend is {pct:.0f}% above your average this month",
                    'icon': '🟡'
                })

    # 3 — Large single transaction (above 3x daily average)
    summary = calculate_summary(df)
    daily_avg = summary['daily_avg']
    if daily_avg > 0:
        large = debits[debits['amount_abs'] > daily_avg * 3]
        for _, row in large.iterrows():
            desc = row.get('description', 'Unknown merchant')
            anomalies.append({
                'type': 'Large Transaction',
                'severity': 'Low',
                'description': f"₹{row['amount_abs']:.0f} at '{desc}' is 3x your daily average",
                'icon': '🟠'
            })

    return anomalies[:8]  # Cap at 8 anomalies max


def get_spending_trend(df):
    """
    Returns daily spending totals for the trend chart
    """
    debits = df[df['type'] == 'Debit']
    if 'date' not in debits.columns:
        return None
    trend = debits.groupby('date')['amount_abs'].sum().reset_index()
    trend.columns = ['date', 'amount']
    trend = trend.sort_values('date')
    return trend


def generate_sample_data():
    """
    Generates realistic sample bank statement data for testing
    So users can try the app without uploading real data
    """
    import numpy as np
    from datetime import datetime, timedelta

    np.random.seed(42)
    start_date = datetime(2025, 1, 1)

    transactions = []

    # Income entries
    for month in range(3):
        transactions.append({
            'date': start_date + timedelta(days=30 * month + 1),
            'description': 'SALARY BUCKMAN INDIA',
            'amount': 75000
        })

    # Regular expenses
    merchants = [
        ('SWIGGY', -350, 8), ('UBER', -180, 12), ('AMAZON SHOPPING', -850, 5),
        ('NETFLIX', -649, 3), ('SPOTIFY', -119, 3), ('ELECTRICITY BILL', -2200, 3),
        ('BIGBASKET', -1200, 4), ('GYM MEMBERSHIP', -1500, 3), ('MEDICAL PHARMACY', -450, 4),
        ('PETROL BUNK', -2500, 3), ('ZOMATO', -420, 6), ('BOOK STORE', -380, 2),
        ('NETFLIX', -649, 1),  # Duplicate Netflix charge
        ('MOVIE TICKETS', -600, 2), ('RESTAURANT', -1800, 4),
    ]

    for merchant, base_amount, count in merchants:
        for _ in range(count):
            day = np.random.randint(1, 88)
            amount = base_amount * (1 + np.random.uniform(-0.1, 0.1))
            transactions.append({
                'date': start_date + timedelta(days=day),
                'description': merchant,
                'amount': round(amount, 2)
            })

    # df = pd.DataFrame(transactions)
    # df = df.sort_values('date').reset_index(drop=True)
    # return df
    df = pd.DataFrame(transactions)
    df = df.sort_values('date').reset_index(drop=True)

    # Add all required columns that load_transactions normally creates
    df['amount_abs'] = df['amount'].abs()
    df['type'] = df['amount'].apply(lambda x: 'Credit' if x > 0 else 'Debit')
    df['month'] = df['date'].dt.to_period('M').astype(str)
    df['week'] = df['date'].dt.isocalendar().week.astype(str)
    df['day_of_week'] = df['date'].dt.day_name()
    df['category'] = 'Uncategorised'

    return df

def anonymise_transactions(df):
    """
    Anonymises transaction data before sending to Gemini
    - Replaces specific merchant names with generic categories
    - Keeps amounts exact (no rounding)
    - Removes any personal identifiers
    """
    df = df.copy()
    
    if 'description' not in df.columns:
        return df

    # Common patterns to anonymise
    replacements = {
        # Salary/Income
        r'(?i)(salary|sal|payroll|wages|stipend).*': 'SALARY CREDIT',
        r'(?i)(freelance|consulting|payment received).*': 'FREELANCE INCOME',
        
        # Food
        r'(?i)swiggy.*': 'FOOD DELIVERY',
        r'(?i)zomato.*': 'FOOD DELIVERY',
        r'(?i)dominos.*': 'RESTAURANT',
        r'(?i)mcdonald.*': 'RESTAURANT',
        r'(?i)starbucks.*': 'CAFE',
        
        # Transport
        r'(?i)uber.*': 'RIDE HAILING',
        r'(?i)ola.*': 'RIDE HAILING',
        r'(?i)rapido.*': 'RIDE HAILING',
        r'(?i)petrol|fuel|bunk.*': 'FUEL',
        r'(?i)irctc|railway.*': 'TRAIN TICKET',
        
        # Shopping
        r'(?i)amazon.*': 'ONLINE SHOPPING',
        r'(?i)flipkart.*': 'ONLINE SHOPPING',
        r'(?i)myntra.*': 'ONLINE SHOPPING',
        r'(?i)meesho.*': 'ONLINE SHOPPING',
        
        # Subscriptions
        r'(?i)netflix.*': 'STREAMING SERVICE',
        r'(?i)spotify.*': 'MUSIC SERVICE',
        r'(?i)hotstar.*': 'STREAMING SERVICE',
        r'(?i)prime.*': 'STREAMING SERVICE',
        r'(?i)youtube.*premium.*': 'STREAMING SERVICE',
        
        # Utilities
        r'(?i)(electricity|bescom|tneb|mseb|bses).*': 'ELECTRICITY BILL',
        r'(?i)(water|bwssb|mcgm).*': 'WATER BILL',
        r'(?i)(airtel|jio|bsnl|vi |vodafone).*': 'PHONE/INTERNET BILL',
        
        # Health
        r'(?i)(pharmacy|medical|apollo|medplus|netmeds).*': 'MEDICAL',
        r'(?i)(hospital|clinic|doctor|lab|diagnostics).*': 'HEALTHCARE',
        
        # Finance
        r'(?i)(emi|loan|mortgage|repayment).*': 'LOAN EMI',
        r'(?i)(insurance|lic|premium).*': 'INSURANCE',
        r'(?i)(mutual fund|mf|sip|zerodha|groww|kuvera).*': 'INVESTMENT',
        
        # UPI/Transfers — remove personal names
        r'(?i)(upi|neft|rtgs|imps).*': 'BANK TRANSFER',
        r'(?i)transfer.*': 'BANK TRANSFER',
    }

    import re
    for pattern, replacement in replacements.items():
        df['description'] = df['description'].str.replace(
            pattern, replacement, regex=True
        )

    return df