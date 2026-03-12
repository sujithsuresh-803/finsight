from google import genai
import json
import os
from dotenv import load_dotenv
from config import GEMINI_API_KEY, MODEL_NAME, CATEGORIES

load_dotenv()

client = genai.Client(api_key=GEMINI_API_KEY)


def categorise_transactions(df):
    """
    Sends transaction descriptions to Gemini
    Returns list of {id, category} pairs
    """
    # Only send description + amount — not the full dataframe
    # Keeps the prompt small and cheap
    transactions = []
    for idx, row in df.iterrows():
        desc = row.get('description', row.get('narration', 'Unknown'))
        amount = row.get('amount_abs', 0)
        transactions.append(f"{idx}. {desc} | ₹{amount:.0f}")

    transaction_text = "\n".join(transactions)
    category_list = list(CATEGORIES.keys())

    prompt = f"""
    You are a financial transaction categoriser.
    Categorise each transaction into exactly one category from this list:
    {category_list}
    
    Rules:
    - Salary, wages, freelance payments → Income
    - UPI transfers between accounts → Transfers
    - Netflix, Spotify, subscriptions → Subscriptions
    - Swiggy, Zomato, restaurants → Food & Dining
    - Uber, Ola, petrol → Transport
    - Amazon, Flipkart, retail → Shopping
    - Hospitals, pharmacy, doctors → Health & Medical
    - Electricity, water, internet → Utilities & Bills
    - Flights, hotels → Travel
    - Schools, courses, books → Education
    - Anything else → Other
    
    Return ONLY a valid JSON array like this:
    [{{"id": 0, "category": "Food & Dining"}}, ...]
    
    No explanation. No markdown. Just the JSON array.
    
    Transactions:
    {transaction_text}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    return json.loads(raw)


def calculate_health_score(summary, anomalies):
    """
    Asks Gemini to calculate a financial health score
    Returns score (int) + reasoning (str)
    """
    prompt = f"""
    You are a certified financial advisor analysing someone's spending data.
    
    Financial Summary:
    - Total Income: ₹{summary['total_income']:,.0f}
    - Total Spent: ₹{summary['total_spent']:,.0f}
    - Net Savings: ₹{summary['net']:,.0f}
    - Savings Rate: {summary['savings_rate']}%
    - Daily Average Spend: ₹{summary['daily_avg']:,.0f}
    - Number of Anomalies Detected: {len(anomalies)}
    - Top Spending Category: {summary['category_spend'].index[0] if len(summary['category_spend']) > 0 else 'Unknown'}
    
    Calculate a Financial Health Score out of 100 based on:
    - Savings rate (40% weight): 20%+ savings = excellent, 10-20% = good, <10% = poor
    - Spending diversity (20% weight): spending spread across many categories = healthy
    - Anomaly count (20% weight): more anomalies = lower score
    - Income vs expense ratio (20% weight): income > expenses = good
    
    Return ONLY a valid JSON object like this:
    {{
        "score": 78,
        "grade": "Good",
        "colour": "#3FB950",
        "summary": "One sentence summary of financial health",
        "strengths": ["strength 1", "strength 2"],
        "improvements": ["improvement 1", "improvement 2"]
    }}
    
    Grade must be one of: Excellent, Good, Fair, Needs Attention
    Colour must be: #3FB950 for Excellent/Good, #F0C040 for Fair, #F85149 for Needs Attention
    
    No explanation. No markdown. Just the JSON.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    return json.loads(raw)


def chat_with_data(question, df, summary, chat_history):
    """
    Conversational AI — answers questions about the user's financial data
    Maintains chat history for context
    """
    # Build a compact data summary to give Gemini context
    category_breakdown = summary['category_spend'].to_dict()
    category_text = "\n".join([
        f"  - {cat}: ₹{amt:,.0f}"
        for cat, amt in list(category_breakdown.items())[:8]
    ])

    # Build chat history for context
    history_text = ""
    if chat_history:
        history_text = "\n".join([
            f"{'User' if msg['role'] == 'user' else 'Assistant'}: {msg['content']}"
            for msg in chat_history[-6:]  # Last 6 messages for context
        ])

    # Sample transactions for context
    sample_txns = ""
    if 'description' in df.columns:
        top_txns = df.nlargest(5, 'amount_abs')[['description', 'amount_abs', 'category']].to_string(index=False)
        sample_txns = f"\nTop 5 transactions:\n{top_txns}"

    prompt = f"""
    You are FinSight AI — a friendly, smart personal finance assistant.
    You have access to the user's complete financial data for this period.
    
    Financial Overview:
    - Total Income: ₹{summary['total_income']:,.0f}
    - Total Spent: ₹{summary['total_spent']:,.0f}
    - Net Savings: ₹{summary['net']:,.0f}
    - Savings Rate: {summary['savings_rate']}%
    - Daily Average: ₹{summary['daily_avg']:,.0f}
    - Total Transactions: {summary['transaction_count']}
    
    Spending by Category:
    {category_text}
    {sample_txns}
    
    Previous conversation:
    {history_text}
    
    User's question: {question}
    
    Instructions:
    - Answer specifically using the financial data above
    - Be conversational, friendly and direct
    - Use ₹ for currency amounts
    - Give actionable advice where relevant
    - Keep response under 150 words
    - Use bullet points for lists
    - If asked something not in the data, say so honestly
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text


def generate_monthly_report(df, summary, health_score, anomalies):
    """
    Generates a full executive-style monthly financial report
    """
    category_breakdown = "\n".join([
        f"  - {cat}: ₹{amt:,.0f}"
        for cat, amt in summary['category_spend'].items()
    ])

    anomaly_text = "\n".join([
        f"  - {a['type']}: {a['description']}"
        for a in anomalies
    ]) if anomalies else "  - No significant anomalies detected"

    prompt = f"""
    You are a personal CFO writing a monthly financial intelligence report.
    
    Data:
    - Period: {df['date'].min().strftime('%d %b %Y') if 'date' in df.columns else 'This period'} 
      to {df['date'].max().strftime('%d %b %Y') if 'date' in df.columns else 'Present'}
    - Health Score: {health_score['score']}/100 ({health_score['grade']})
    - Total Income: ₹{summary['total_income']:,.0f}
    - Total Spent: ₹{summary['total_spent']:,.0f}
    - Net Savings: ₹{summary['net']:,.0f}
    - Savings Rate: {summary['savings_rate']}%
    - Daily Average Spend: ₹{summary['daily_avg']:,.0f}
    
    Spending Breakdown:
    {category_breakdown}
    
    Anomalies Detected:
    {anomaly_text}
    
    Write a sharp, personalised monthly financial report with these sections:
    
    ## 📊 Executive Summary
    3 sentences covering overall financial health this period.
    
    ## 💪 What You Did Well
    2-3 specific positives from the data.
    
    ## ⚠️ Areas of Concern
    2-3 specific issues that need attention.
    
    ## 🎯 Action Plan for Next Month
    5 specific, actionable steps with estimated savings impact.
    
    ## 💡 Smart Money Tips
    3 personalised tips based on their specific spending patterns.
    
    Write like a smart friend who happens to be a CFO.
    Be specific, use the actual numbers, and be direct.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text