import streamlit as st
import pandas as pd

from analyser import (
    categorise_transactions, calculate_health_score,
    chat_with_data, generate_monthly_report
)
from visualiser import (
    plot_health_gauge, plot_spending_donut, plot_spending_trend,
    plot_category_bars, plot_income_vs_expense, plot_day_of_week
)

from processor import (
    load_transactions, apply_categories, calculate_summary,
    detect_anomalies, get_spending_trend, generate_sample_data,
    anonymise_transactions
)

# ── PAGE CONFIG ──
st.set_page_config(
    page_title="FinSight AI",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CUSTOM CSS ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

* { font-family: 'Inter', sans-serif !important; }

/* Background */
.stApp { background: #0D1117; color: #E6EDF3; }
[data-testid="stSidebar"] {
    background: #161B22 !important;
    border-right: 1px solid #30363D;
}

/* Hide default Streamlit elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; }

/* Metric cards */
[data-testid="stMetric"] {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 16px 20px;
    transition: border-color 0.2s;
}
[data-testid="stMetric"]:hover { border-color: #58A6FF; }
[data-testid="stMetricLabel"] { color: #8B949E !important; font-size: 0.75rem !important; }
[data-testid="stMetricValue"] { color: #E6EDF3 !important; font-size: 1.6rem !important; font-weight: 700 !important; }
[data-testid="stMetricDelta"] { font-size: 0.75rem !important; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #238636, #2EA043) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    transition: all 0.2s !important;
    width: 100% !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(35,134,54,0.4) !important;
}

/* Primary button override */
.primary-btn > button {
    background: linear-gradient(135deg, #1F6FEB, #388BFD) !important;
}
.primary-btn > button:hover {
    box-shadow: 0 4px 16px rgba(31,111,235,0.4) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #161B22;
    border-radius: 10px;
    padding: 4px;
    border: 1px solid #30363D;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #8B949E !important;
    border-radius: 8px !important;
    padding: 8px 20px !important;
    font-weight: 500 !important;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background: #21262D !important;
    color: #E6EDF3 !important;
}

/* Fix sidebar collapse on card hover */
[data-testid="stSidebar"] {
    min-width: 240px !important;
}

[data-testid="stSidebarCollapsedControl"] { display: none !important; }
section[data-testid="stSidebar"] { 
    min-width: 280px !important; 
    max-width: 280px !important;
    transform: none !important;
}

/* Input fields */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #161B22 !important;
    border: 1px solid #30363D !important;
    border-radius: 8px !important;
    color: #E6EDF3 !important;
    font-size: 0.9rem !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #58A6FF !important;
    box-shadow: 0 0 0 3px rgba(88,166,255,0.1) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #161B22;
    border: 2px dashed #30363D;
    border-radius: 12px;
    padding: 20px;
    transition: border-color 0.2s;
}
[data-testid="stFileUploader"]:hover { border-color: #58A6FF; }

/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid #30363D;
    border-radius: 12px;
    overflow: hidden;
}

/* Selectbox */
[data-testid="stSelectbox"] > div > div {
    background: #161B22 !important;
    border: 1px solid #30363D !important;
    border-radius: 8px !important;
    color: #E6EDF3 !important;
}

/* Spinner */
.stSpinner > div { border-top-color: #58A6FF !important; }

/* Divider */
hr { border-color: #21262D !important; }

/* Custom card */
.fin-card {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 12px;
    transition: border-color 0.2s, transform 0.2s;
}
.fin-card:hover { border-color: #58A6FF; transform: translateY(-1px); }

/* Anomaly cards */
.anomaly-high {
    background: rgba(248,81,73,0.08);
    border: 1px solid rgba(248,81,73,0.3);
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 8px;
}
.anomaly-medium {
    background: rgba(240,192,64,0.08);
    border: 1px solid rgba(240,192,64,0.3);
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 8px;
}
.anomaly-low {
    background: rgba(88,166,255,0.08);
    border: 1px solid rgba(88,166,255,0.3);
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 8px;
}

/* Chat bubbles */
.chat-user {
    background: linear-gradient(135deg, #1F6FEB, #388BFD);
    border-radius: 18px 18px 4px 18px;
    padding: 12px 16px;
    margin: 6px 0 6px 20%;
    color: white;
    font-size: 0.88rem;
    line-height: 1.6;
}
.chat-ai {
    background: #21262D;
    border: 1px solid #30363D;
    border-radius: 18px 18px 18px 4px;
    padding: 12px 16px;
    margin: 6px 20% 6px 0;
    color: #E6EDF3;
    font-size: 0.88rem;
    line-height: 1.6;
}
.chat-ai-name {
    font-size: 0.7rem;
    color: #58A6FF;
    font-weight: 600;
    margin-bottom: 4px;
    font-family: 'JetBrains Mono', monospace;
}

/* Hide sidebar collapse button completely */
button[kind="header"] { display: none !important; }
[data-testid="stSidebarCollapseButton"] { display: none !important; }
[data-testid="stSidebarCollapsedControl"] { display: none !important; }
span.st-emotion-cache-1f3w014 { display: none !important; }

/* Section headers */
.sec-header {
    font-size: 0.65rem;
    font-weight: 700;
    color: #58A6FF;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 12px;
    font-family: 'JetBrains Mono', monospace;
    display: flex;
    align-items: center;
    gap: 8px;
}
.sec-header::before {
    content: '';
    width: 16px;
    height: 1px;
    background: #58A6FF;
}

/* Score badge */
.score-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 100px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
}

/* Sidebar stats */
.sidebar-stat {
    background: #21262D;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 8px;
}
.sidebar-stat-label {
    font-size: 0.65rem;
    color: #8B949E;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 2px;
}
.sidebar-stat-value {
    font-size: 1rem;
    font-weight: 700;
    color: #E6EDF3;
}

/* Progress bar custom */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #1F6FEB, #58A6FF) !important;
    border-radius: 4px !important;
}
</style>
""", unsafe_allow_html=True)


# ── SESSION STATE INIT ──
if 'df' not in st.session_state:
    st.session_state.df = None
if 'summary' not in st.session_state:
    st.session_state.summary = None
if 'health' not in st.session_state:
    st.session_state.health = None
if 'anomalies' not in st.session_state:
    st.session_state.anomalies = []
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'report' not in st.session_state:
    st.session_state.report = None
if 'analysed' not in st.session_state:
    st.session_state.analysed = False


# ── SIDEBAR ──
# ── SIDEBAR ──
with st.sidebar:
    st.markdown("""
    <div style='padding: 8px 0 16px'>
        <div style='font-size:1.4rem; font-weight:700; color:#E6EDF3'>💰 FinSight AI</div>
        <div style='font-size:0.72rem; color:#8B949E; margin-top:2px'>Personal Finance Intelligence</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Upload section
    st.markdown('<div class="sec-header">Upload Statement</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drop your bank statement CSV",
        type=["csv"],
        label_visibility="collapsed"
    )

    if uploaded_file is not None:
        if st.session_state.df is None or st.session_state.get('last_file') != uploaded_file.name:
            with st.spinner("Loading file..."):
                st.session_state.df = load_transactions(uploaded_file)
                st.session_state.analysed = False
                st.session_state.chat_history = []
                st.session_state.report = None
                st.session_state['last_file'] = uploaded_file.name
            st.success(f"✅ {len(st.session_state.df)} transactions loaded!")

    st.markdown("<div style='margin: 8px 0; text-align:center; color:#8B949E; font-size:0.75rem'>or</div>",
                unsafe_allow_html=True)

    if st.button("🎲 Load Sample Data", key="load_sample"):
        sample_df = generate_sample_data()
        st.session_state.df = sample_df
        st.session_state.analysed = False
        st.session_state.chat_history = []
        st.session_state.report = None
        st.success("Sample data loaded!")

    st.divider()

    # Privacy + Analyse section — only show when data loaded and not yet analysed
    if st.session_state.df is not None and not st.session_state.analysed:
        st.markdown('<div class="sec-header">Privacy</div>', unsafe_allow_html=True)

        anonymise = st.checkbox(
            "🔒 Anonymise my data",
            value=True,
            key="anonymise_toggle",
            help="Replaces merchant names with generic categories before sending to Gemini AI"
        )

        if anonymise:
            st.markdown("""
            <div style='background:rgba(63,185,80,0.08); border:1px solid rgba(63,185,80,0.2);
                        border-radius:8px; padding:10px 12px; margin-bottom:12px;
                        font-size:0.75rem; color:#3FB950; line-height:1.6'>
                ✓ Merchant names will be generalised<br>
                ✓ Personal identifiers removed<br>
                ✓ Amounts sent as-is
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='background:rgba(240,192,64,0.08); border:1px solid rgba(240,192,64,0.2);
                        border-radius:8px; padding:10px 12px; margin-bottom:12px;
                        font-size:0.75rem; color:#F0C040; line-height:1.6'>
                ⚠ Raw merchant names will be sent to Gemini API
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="sec-header">Analysis</div>', unsafe_allow_html=True)

        if st.button("🚀 Start Analysing", key="start_analyse"):
            df_to_analyse = anonymise_transactions(st.session_state.df) if anonymise else st.session_state.df

            with st.spinner("Categorising transactions..."):
                categories = categorise_transactions(df_to_analyse)
                st.session_state.df = apply_categories(st.session_state.df, categories)

            summary = calculate_summary(st.session_state.df)
            st.session_state.summary = summary

            with st.spinner("Detecting anomalies..."):
                anomalies = detect_anomalies(st.session_state.df)
                st.session_state.anomalies = anomalies

            with st.spinner("Calculating health score..."):
                health = calculate_health_score(summary, anomalies)
                st.session_state.health = health

            st.session_state.analysed = True
            st.success("✅ Analysis complete!")
            st.rerun()

    # Sidebar stats — only show after analysis
    if st.session_state.analysed and st.session_state.summary:
        s = st.session_state.summary
        h = st.session_state.health

        st.divider()
        st.markdown('<div class="sec-header">Quick Stats</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="sidebar-stat">
            <div class="sidebar-stat-label">Health Score</div>
            <div class="sidebar-stat-value" style="color:{h['colour']}">{h['score']}/100</div>
        </div>
        <div class="sidebar-stat">
            <div class="sidebar-stat-label">Total Spent</div>
            <div class="sidebar-stat-value">₹{s['total_spent']:,.0f}</div>
        </div>
        <div class="sidebar-stat">
            <div class="sidebar-stat-label">Savings Rate</div>
            <div class="sidebar-stat-value" style="color:{'#3FB950' if s['savings_rate'] > 20 else '#F0C040' if s['savings_rate'] > 10 else '#F85149'}">
                {s['savings_rate']}%
            </div>
        </div>
        <div class="sidebar-stat">
            <div class="sidebar-stat-label">Anomalies</div>
            <div class="sidebar-stat-value" style="color:{'#F85149' if len(st.session_state.anomalies) > 0 else '#3FB950'}">
                {len(st.session_state.anomalies)} detected
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        if st.button("🔄 Reset & Upload New", key="reset_btn"):
            for key in ['df', 'summary', 'health', 'report', 'last_file']:
                st.session_state[key] = None
            st.session_state.anomalies = []
            st.session_state.chat_history = []
            st.session_state.analysed = False
            st.rerun()

    # Show features in sidebar when no data loaded
    if not st.session_state.analysed and st.session_state.df is None:
        st.divider()
        st.markdown('<div class="sec-header">What you\'ll get</div>', unsafe_allow_html=True)
        st.markdown("""
        <div style='font-size:0.8rem; color:#8B949E; line-height:2'>
            🎯 &nbsp; Financial health score /100<br>
            ⚠️ &nbsp; Duplicate & anomaly detection<br>
            📊 &nbsp; Spending breakdown by category<br>
            📈 &nbsp; Spending trends over time<br>
            💬 &nbsp; AI chat — ask anything<br>
            📋 &nbsp; CFO-style monthly report
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.markdown("""
    <div style='font-size:0.68rem; color:#8B949E; line-height:1.6'>
        Built by <strong style='color:#E6EDF3'>Sujith Suresh</strong><br>
        Product Operations Manager<br>
        <a href='https://linkedin.com/in/sujith-suresh' style='color:#58A6FF'>LinkedIn</a> ·
        <a href='https://sujithsuresh-803.github.io' style='color:#58A6FF'>Portfolio</a>
    </div>
    """, unsafe_allow_html=True)
# ── MAIN CONTENT ──

# Landing state — no data loaded
if st.session_state.df is None:
    # st.markdown("""
    # <div style='text-align:center; padding: 80px 20px 40px'>
    #     <div style='font-size:3.5rem; margin-bottom:16px'>💰</div>
    #     <h1 style='font-size:2.4rem; font-weight:700; color:#E6EDF3; letter-spacing:-0.03em; margin-bottom:12px'>
    #         FinSight AI
    #     </h1>
    #     <p style='font-size:1rem; color:#8B949E; max-width:420px; margin:0 auto; line-height:1.8'>
    #         Your personal AI-powered CFO.<br>Upload your bank statement to get started.
    #     </p>
    # </div>
    # """, unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align:center; padding: 80px 20px 40px'>
        <div style='font-size:3.5rem; margin-bottom:16px'>💰</div>
        <h1 style='font-size:2.4rem; font-weight:700; color:#E6EDF3; letter-spacing:-0.03em; margin-bottom:12px'>
            FinSight AI
        </h1>
        <p style='font-size:1rem; color:#8B949E; max-width:420px; margin:0 auto; line-height:1.8'>
            Your personal AI-powered CFO.<br>Upload your bank statement to get started.
        </p>
    </div>

    <div style='max-width:480px; margin:0 auto; padding: 0 20px 60px'>
        <div style='background:#161B22; border:1px solid #30363D; border-radius:12px; padding:20px 24px'>
            <div style='font-size:0.65rem; font-weight:700; color:#58A6FF; text-transform:uppercase;
                        letter-spacing:0.1em; margin-bottom:14px; font-family:monospace'>
                — CSV Format
            </div>
            <div style='font-size:0.82rem; color:#8B949E; line-height:1.5; margin-bottom:16px'>
                Works with any bank export. FinSight auto-detects your columns.
            </div>
            <div style='display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px'>
                <div style='background:#21262D; border-radius:8px; padding:10px 12px;
                            border:1px solid #30363D; text-align:center'>
                    <div style='font-size:1rem; margin-bottom:4px'>📅</div>
                    <div style='font-size:0.72rem; font-weight:600; color:#E6EDF3; margin-bottom:2px'>Date</div>
                    <div style='font-size:0.65rem; color:#8B949E'>Optional</div>
                </div>
                <div style='background:#21262D; border-radius:8px; padding:10px 12px;
                            border:1px solid #238636; text-align:center'>
                    <div style='font-size:1rem; margin-bottom:4px'>💳</div>
                    <div style='font-size:0.72rem; font-weight:600; color:#E6EDF3; margin-bottom:2px'>Amount</div>
                    <div style='font-size:0.65rem; color:#3FB950'>Required</div>
                </div>
                <div style='background:#21262D; border-radius:8px; padding:10px 12px;
                            border:1px solid #30363D; text-align:center'>
                    <div style='font-size:1rem; margin-bottom:4px'>📝</div>
                    <div style='font-size:0.72rem; font-weight:600; color:#E6EDF3; margin-bottom:2px'>Description</div>
                    <div style='font-size:0.65rem; color:#8B949E'>Optional</div>
                </div>
            </div>
            <div style='margin-top:14px; padding:10px 12px; background:#0D1117;
                        border-radius:8px; font-family:monospace; font-size:0.72rem; color:#8B949E'>
                Works with: HDFC · SBI · ICICI · Axis · Kotak · any bank CSV
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()
# if st.session_state.df is None:
#     st.markdown("""
#     <div style='text-align:center; padding: 60px 20px 40px'>
#         <div style='font-size:3.5rem; margin-bottom:12px'>💰</div>
#         <h1 style='font-size:2.4rem; font-weight:700; color:#E6EDF3; letter-spacing:-0.03em; margin-bottom:12px'>
#             FinSight AI
#         </h1>
#         <p style='font-size:1.05rem; color:#8B949E; max-width:500px; margin:0 auto 32px; line-height:1.7'>
#             Your personal AI-powered CFO. Upload your bank statement and get
#             <strong style='color:#E6EDF3'>instant insights</strong>,
#             <strong style='color:#E6EDF3'>anomaly detection</strong>, and a
#             <strong style='color:#E6EDF3'>financial health score</strong> — in seconds.
#         </p>
#     </div>
#     """, unsafe_allow_html=True)

#     # Feature cards
#     c1, c2, c3, c4 = st.columns(4)
#     features = [
#         ("🎯", "Health Score", "AI scores your financial health out of 100 with personalised tips"),
#         ("⚠️", "Anomaly Detection", "Catches duplicate charges, spending spikes, and subscription creep"),
#         ("💬", "AI Chat", "Ask anything about your money in plain English"),
#         ("📊", "Smart Reports", "Executive-style monthly report ready to download"),
#     ]
#     for col, (icon, title, desc) in zip([c1, c2, c3, c4], features):
#         with col:
#             st.markdown(f"""
#             <div class="fin-card" style='text-align:center'>
#                 <div style='font-size:1.8rem; margin-bottom:10px'>{icon}</div>
#                 <div style='font-weight:700; font-size:0.9rem; margin-bottom:6px'>{title}</div>
#                 <div style='font-size:0.78rem; color:#8B949E; line-height:1.5'>{desc}</div>
#             </div>
#             """, unsafe_allow_html=True)

#     st.markdown("""
#     <div style='text-align:center; margin-top:32px;
#                 background:rgba(88,166,255,0.06);
#                 border:1px solid rgba(88,166,255,0.2);
#                 border-radius:12px; padding:20px 32px;
#                 max-width:480px; margin-left:auto; margin-right:auto'>
#         <div style='font-size:1.1rem; margin-bottom:8px'>👈</div>
#         <div style='font-weight:600; font-size:0.9rem; margin-bottom:6px; color:#E6EDF3'>
#             Get started in seconds
#         </div>
#         <div style='font-size:0.8rem; color:#8B949E; line-height:1.7'>
#             Open the sidebar and click <strong style='color:#58A6FF'>Load Sample Data</strong>
#             to try a demo instantly — or upload your own bank statement CSV.
#         </div>
#     </div>
#     """, unsafe_allow_html=True)
#     st.stop()


# Data loaded but not yet analysed
if not st.session_state.analysed:
    st.markdown("## 📂 Data Loaded")
    df = st.session_state.df

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Transactions", len(df))
    with col2:
        st.metric("Columns Detected", len(df.columns))
    with col3:
        if 'date' in df.columns:
            st.metric("Date Range", f"{df['date'].min().strftime('%d %b')} – {df['date'].max().strftime('%d %b %Y')}")
        else:
            st.metric("Date Range", "No date column")

    st.markdown("### Preview")
    st.dataframe(df.head(10), use_container_width=True, height=300)

    st.markdown("""
    <div style='text-align:center; margin-top:20px; color:#8B949E; font-size:0.85rem'>
        ← Click <strong style='color:#E6EDF3'>Analyse My Finances</strong> in the sidebar to continue
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ── ANALYSED — FULL DASHBOARD ──
df = st.session_state.df
summary = st.session_state.summary
health = st.session_state.health
anomalies = st.session_state.anomalies

# Page header
st.markdown(f"""
<div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:20px'>
    <div>
        <h1 style='font-size:1.8rem; font-weight:700; margin:0; letter-spacing:-0.02em'>
            💰 FinSight AI
        </h1>
        <p style='color:#8B949E; margin:4px 0 0; font-size:0.82rem'>
            {summary['transaction_count']} transactions analysed ·
            {len(anomalies)} anomalies detected ·
            Health Score:
            <strong style='color:{health['colour']}'>{health['score']}/100</strong>
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

# ── TABS ──
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Dashboard",
    "⚠️ Anomalies",
    "💬 AI Chat",
    "📋 Report"
])


# ════════════════════════════════
# TAB 1 — DASHBOARD
# ════════════════════════════════
with tab1:

    # Metric row
    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        st.metric("💰 Income", f"₹{summary['total_income']:,.0f}")
    with m2:
        st.metric("💸 Spent", f"₹{summary['total_spent']:,.0f}")
    with m3:
        delta_color = "normal" if summary['net'] >= 0 else "inverse"
        st.metric("🏦 Saved", f"₹{summary['net']:,.0f}",
                  delta=f"{summary['savings_rate']}% savings rate",
                  delta_color=delta_color)
    with m4:
        st.metric("📅 Daily Avg", f"₹{summary['daily_avg']:,.0f}")
    with m5:
        st.metric("🔢 Transactions", summary['transaction_count'])

    st.markdown("<br>", unsafe_allow_html=True)

    # Row 1 — Health score + donut + income vs expense
    r1c1, r1c2, r1c3 = st.columns([1, 1.4, 1])

    with r1c1:
        st.markdown('<div class="sec-header">Health Score</div>', unsafe_allow_html=True)
        st.plotly_chart(
            plot_health_gauge(health['score'], health['colour'], health['grade']),
            use_container_width=True
        )
        st.markdown(f"""
        <div style='font-size:0.8rem; color:#8B949E; text-align:center; margin-top:-10px; line-height:1.6'>
            {health['summary']}
        </div>
        """, unsafe_allow_html=True)

    with r1c2:
        st.markdown('<div class="sec-header">Spending Breakdown</div>', unsafe_allow_html=True)
        st.plotly_chart(
            plot_spending_donut(summary['category_spend']),
            use_container_width=True
        )

    with r1c3:
        st.markdown('<div class="sec-header">Income vs Expense</div>', unsafe_allow_html=True)
        st.plotly_chart(
            plot_income_vs_expense(summary),
            use_container_width=True
        )

    st.divider()

    # Row 2 — Trend + Day of week
    r2c1, r2c2 = st.columns([1.6, 1])

    with r2c1:
        st.markdown('<div class="sec-header">Spending Trend</div>', unsafe_allow_html=True)
        trend = get_spending_trend(df)
        if trend is not None:
            st.plotly_chart(plot_spending_trend(trend), use_container_width=True)
        else:
            st.info("No date column detected for trend chart")

    with r2c2:
        st.markdown('<div class="sec-header">Spending by Day</div>', unsafe_allow_html=True)
        day_fig = plot_day_of_week(df)
        if day_fig:
            st.plotly_chart(day_fig, use_container_width=True)
        else:
            st.info("No date data available")

    st.divider()

    # Row 3 — Category bars + strengths/improvements
    r3c1, r3c2 = st.columns([1.4, 1])

    with r3c1:
        st.markdown('<div class="sec-header">Category Breakdown</div>', unsafe_allow_html=True)
        st.plotly_chart(
            plot_category_bars(summary['category_spend']),
            use_container_width=True
        )

    with r3c2:
        st.markdown('<div class="sec-header">AI Insights</div>', unsafe_allow_html=True)

        st.markdown("**💪 Strengths**")
        for s in health.get('strengths', []):
            st.markdown(f"""
            <div style='display:flex; gap:8px; margin-bottom:8px; align-items:flex-start'>
                <span style='color:#3FB950; font-size:0.8rem; margin-top:2px'>✓</span>
                <span style='font-size:0.82rem; color:#8B949E; line-height:1.5'>{s}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("**🎯 Improvements**")
        for imp in health.get('improvements', []):
            st.markdown(f"""
            <div style='display:flex; gap:8px; margin-bottom:8px; align-items:flex-start'>
                <span style='color:#F0C040; font-size:0.8rem; margin-top:2px'>→</span>
                <span style='font-size:0.82rem; color:#8B949E; line-height:1.5'>{imp}</span>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # Transactions table with filters
    st.markdown('<div class="sec-header">Transaction Explorer</div>', unsafe_allow_html=True)

    f1, f2, f3, f4 = st.columns(4)
    with f1:
        type_filter = st.selectbox("Type", ["All", "Debit", "Credit"])
    with f2:
        cat_options = ["All"] + sorted(df['category'].unique().tolist())
        cat_filter = st.selectbox("Category", cat_options)
    with f3:
        sort_by = st.selectbox("Sort by", ["Date", "Amount (High→Low)", "Amount (Low→High)"])
    with f4:
        search = st.text_input("🔍 Search", placeholder="merchant name...")

    filtered = df.copy()
    if type_filter != "All":
        filtered = filtered[filtered['type'] == type_filter]
    if cat_filter != "All":
        filtered = filtered[filtered['category'] == cat_filter]
    if search:
        if 'description' in filtered.columns:
            filtered = filtered[filtered['description'].str.contains(search, case=False, na=False)]
    if sort_by == "Amount (High→Low)":
        filtered = filtered.sort_values('amount_abs', ascending=False)
    elif sort_by == "Amount (Low→High)":
        filtered = filtered.sort_values('amount_abs', ascending=True)
    elif 'date' in filtered.columns:
        filtered = filtered.sort_values('date', ascending=False)

    display_cols = [c for c in ['date', 'description', 'amount', 'category', 'type'] if c in filtered.columns]
    st.dataframe(filtered[display_cols], use_container_width=True, height=300)
    st.caption(f"Showing {len(filtered)} of {len(df)} transactions")

    # Download
    csv = filtered.to_csv(index=False)
    st.download_button(
        "⬇️ Download Filtered Data",
        data=csv,
        file_name="finsight_transactions.csv",
        mime="text/csv"
    )


# ════════════════════════════════
# TAB 2 — ANOMALIES
# ════════════════════════════════
with tab2:
    st.markdown('<div class="sec-header">Detected Anomalies</div>', unsafe_allow_html=True)

    if not anomalies:
        st.markdown("""
        <div style='text-align:center; padding:48px 20px'>
            <div style='font-size:2.5rem; margin-bottom:12px'>✅</div>
            <div style='font-size:1.1rem; font-weight:600; margin-bottom:8px'>No anomalies detected</div>
            <div style='color:#8B949E; font-size:0.85rem'>Your spending looks clean this period</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Summary counts
        high = sum(1 for a in anomalies if a['severity'] == 'High')
        med = sum(1 for a in anomalies if a['severity'] == 'Medium')
        low = sum(1 for a in anomalies if a['severity'] == 'Low')

        ac1, ac2, ac3 = st.columns(3)
        with ac1:
            st.metric("🔴 High Severity", high)
        with ac2:
            st.metric("🟡 Medium Severity", med)
        with ac3:
            st.metric("🟠 Low Severity", low)

        st.markdown("<br>", unsafe_allow_html=True)

        # Severity filter
        sev_filter = st.selectbox(
            "Filter by severity",
            ["All", "High", "Medium", "Low"],
            key="sev_filter"
        )

        filtered_anomalies = anomalies if sev_filter == "All" else [
            a for a in anomalies if a['severity'] == sev_filter
        ]

        for a in filtered_anomalies:
            css_class = f"anomaly-{a['severity'].lower()}"
            st.markdown(f"""
            <div class="{css_class}">
                <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px'>
                    <div style='font-weight:600; font-size:0.88rem'>
                        {a['icon']} {a['type']}
                    </div>
                    <div style='font-size:0.65rem; font-weight:700; color:#8B949E;
                                text-transform:uppercase; letter-spacing:0.08em;
                                background:#21262D; padding:2px 8px; border-radius:4px'>
                        {a['severity']}
                    </div>
                </div>
                <div style='font-size:0.82rem; color:#8B949E; line-height:1.5'>
                    {a['description']}
                </div>
            </div>
            """, unsafe_allow_html=True)


# ════════════════════════════════
# TAB 3 — AI CHAT
# ════════════════════════════════
with tab3:
    st.markdown('<div class="sec-header">Chat with your finances</div>', unsafe_allow_html=True)

    # Suggested questions
    st.markdown("**💡 Try asking:**")
    sq1, sq2, sq3, sq4 = st.columns(4)
    suggestions = [
        "Where did I overspend?",
        "How much on food?",
        "Am I saving enough?",
        "What's my biggest expense?"
    ]
    for col, q in zip([sq1, sq2, sq3, sq4], suggestions):
        with col:
            if st.button(q, key=f"sq_{q}"):
                st.session_state.chat_history.append({'role': 'user', 'content': q})
                with st.spinner("FinSight is thinking..."):
                    reply = chat_with_data(q, df, summary, st.session_state.chat_history)
                st.session_state.chat_history.append({'role': 'assistant', 'content': reply})
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Chat history
    chat_container = st.container()
    with chat_container:
        if not st.session_state.chat_history:
            st.markdown("""
            <div style='text-align:center; padding:32px; color:#8B949E; font-size:0.85rem'>
                Ask me anything about your finances above ↑
            </div>
            """, unsafe_allow_html=True)
        else:
            for msg in st.session_state.chat_history:
                if msg['role'] == 'user':
                    st.markdown(f'<div class="chat-user">{msg["content"]}</div>',
                                unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div>
                        <div class="chat-ai-name">💰 FinSight AI</div>
                        <div class="chat-ai">{msg["content"]}</div>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Chat input
    cc1, cc2 = st.columns([5, 1])
    with cc1:
        user_input = st.text_input(
            "Message",
            placeholder="Ask anything about your spending...",
            label_visibility="collapsed",
            key="chat_input"
        )
    with cc2:
        send = st.button("Send →", key="send_btn")

    if (send or user_input) and user_input.strip():
        st.session_state.chat_history.append({'role': 'user', 'content': user_input})
        with st.spinner("FinSight is thinking..."):
            reply = chat_with_data(
                user_input, df, summary,
                st.session_state.chat_history
            )
        st.session_state.chat_history.append({'role': 'assistant', 'content': reply})
        st.rerun()

    # Clear chat
    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat", key="clear_chat"):
            st.session_state.chat_history = []
            st.rerun()


# ════════════════════════════════
# TAB 4 — REPORT
# ════════════════════════════════
with tab4:
    st.markdown('<div class="sec-header">Monthly Intelligence Report</div>', unsafe_allow_html=True)

    if not st.session_state.report:
        st.markdown("""
        <div class="fin-card" style='text-align:center; padding:32px'>
            <div style='font-size:2rem; margin-bottom:12px'>📋</div>
            <div style='font-weight:600; margin-bottom:8px'>Generate Your Financial Report</div>
            <div style='color:#8B949E; font-size:0.85rem; margin-bottom:20px'>
                AI generates a personalised CFO-style report with insights,
                action plan and money-saving tips based on your actual data.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("✨ Generate Report", key="gen_report"):
            with st.spinner("Your personal CFO is writing your report..."):
                report = generate_monthly_report(df, summary, health, anomalies)
                st.session_state.report = report
            st.rerun()
    else:
        # Report header
        st.markdown(f"""
        <div class="fin-card">
            <div style='display:flex; justify-content:space-between; align-items:center'>
                <div>
                    <div style='font-weight:700; font-size:1rem'>Financial Intelligence Report</div>
                    <div style='color:#8B949E; font-size:0.78rem; margin-top:2px'>
                        Generated by FinSight AI · Powered by Gemini
                    </div>
                </div>
                <div style='font-size:1.8rem; font-weight:700; color:{health["colour"]}'>
                    {health["score"]}/100
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(st.session_state.report)

        st.divider()

        # Downloads
        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                "⬇️ Download Report (TXT)",
                data=st.session_state.report,
                file_name="finsight_report.txt",
                mime="text/plain"
            )
        with d2:
            if st.button("🔄 Regenerate Report", key="regen"):
                st.session_state.report = None
                st.rerun()
