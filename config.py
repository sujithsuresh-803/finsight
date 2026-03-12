import os
from dotenv import load_dotenv

load_dotenv()

# API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash"

# App
APP_TITLE = "FinSight AI"
APP_ICON = "💰"

# Finance categories with emojis — used throughout the app
CATEGORIES = {
    "Food & Dining": "🍔",
    "Transport": "🚗",
    "Shopping": "🛍️",
    "Entertainment": "🎬",
    "Health & Medical": "💊",
    "Utilities & Bills": "💡",
    "Subscriptions": "📱",
    "Education": "📚",
    "Travel": "✈️",
    "Income": "💰",
    "Transfers": "🔄",
    "Other": "📦"
}

# Health score thresholds
SCORE_EXCELLENT = 85
SCORE_GOOD = 70
SCORE_FAIR = 50

# Anomaly detection — flag if spending in category exceeds this % above average
ANOMALY_THRESHOLD = 0.40  # 40% above personal baseline = flagged