import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from config import CATEGORIES


def plot_health_gauge(score, colour, grade):
    """
    Circular gauge chart for financial health score
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': grade, 'font': {'size': 18, 'color': '#E6EDF3', 'family': 'Inter'}},
        number={'font': {'size': 48, 'color': colour, 'family': 'Inter'}, 'suffix': ''},
        gauge={
            'axis': {
                'range': [0, 100],
                'tickwidth': 1,
                'tickcolor': '#30363D',
                'tickfont': {'color': '#8B949E', 'size': 10}
            },
            'bar': {'color': colour, 'thickness': 0.3},
            'bgcolor': '#1C2128',
            'borderwidth': 0,
            'steps': [
                {'range': [0, 50], 'color': '#1C2128'},
                {'range': [50, 70], 'color': '#21262D'},
                {'range': [70, 85], 'color': '#21262D'},
                {'range': [85, 100], 'color': '#21262D'},
            ],
            'threshold': {
                'line': {'color': colour, 'width': 3},
                'thickness': 0.8,
                'value': score
            }
        }
    ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': '#E6EDF3', 'family': 'Inter'},
        height=220,
        margin=dict(t=40, b=10, l=20, r=20)
    )

    return fig


def plot_spending_donut(category_spend):
    """
    Donut chart of spending by category with emojis
    """
    labels = [f"{CATEGORIES.get(cat, '📦')} {cat}" for cat in category_spend.index]
    values = category_spend.values

    colours = [
        '#FF9900', '#58A6FF', '#3FB950', '#F85149',
        '#F0C040', '#9D4EDD', '#FF6B35', '#00D2FF',
        '#A8FF3E', '#FF3CAC', '#784BA0', '#2B86C5'
    ]

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=colours[:len(labels)], line=dict(color='#0D1117', width=2)),
        textinfo='percent',
        textfont=dict(size=11, color='#E6EDF3'),
        hovertemplate='<b>%{label}</b><br>₹%{value:,.0f}<br>%{percent}<extra></extra>'
    ))

    fig.add_annotation(
        text="Spending<br>Split",
        x=0.5, y=0.5,
        font=dict(size=12, color='#8B949E', family='Inter'),
        showarrow=False
    )

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E6EDF3', family='Inter'),
        showlegend=True,
        legend=dict(
            font=dict(size=10, color='#8B949E'),
            bgcolor='rgba(0,0,0,0)',
            orientation='v',
            x=1.05
        ),
        height=280,
        margin=dict(t=20, b=20, l=0, r=120)
    )

    return fig


def plot_spending_trend(trend_df):
    """
    Area line chart of daily spending over time
    """
    fig = go.Figure()

    # Shaded area
    fig.add_trace(go.Scatter(
        x=trend_df['date'],
        y=trend_df['amount'],
        fill='tozeroy',
        fillcolor='rgba(88, 166, 255, 0.08)',
        line=dict(color='#58A6FF', width=2),
        mode='lines',
        name='Daily Spend',
        hovertemplate='<b>%{x|%d %b}</b><br>₹%{y:,.0f}<extra></extra>'
    ))

    # Rolling 7-day average
    if len(trend_df) > 7:
        trend_df = trend_df.copy()
        trend_df['rolling_avg'] = trend_df['amount'].rolling(7).mean()
        fig.add_trace(go.Scatter(
            x=trend_df['date'],
            y=trend_df['rolling_avg'],
            line=dict(color='#FF9900', width=2, dash='dash'),
            mode='lines',
            name='7-day Average',
            hovertemplate='<b>7-day avg</b><br>₹%{y:,.0f}<extra></extra>'
        ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E6EDF3', family='Inter'),
        height=240,
        margin=dict(t=20, b=30, l=50, r=20),
        xaxis=dict(gridcolor='#21262D', tickfont=dict(size=10), showgrid=True),
        yaxis=dict(gridcolor='#21262D', tickfont=dict(size=10), tickprefix='₹', showgrid=True),
        legend=dict(
            font=dict(size=10, color='#8B949E'),
            bgcolor='rgba(0,0,0,0)',
            orientation='h',
            y=-0.15
        ),
        hovermode='x unified'
    )

    return fig


def plot_category_bars(category_spend):
    """
    Horizontal bar chart — spending by category
    """
    df = category_spend.reset_index()
    df.columns = ['category', 'amount']
    df = df.sort_values('amount', ascending=True)
    df['label'] = df['category'].apply(lambda x: f"{CATEGORIES.get(x, '📦')} {x}")

    colours = ['#FF9900' if i == len(df) - 1 else '#58A6FF'
               for i in range(len(df))]

    fig = go.Figure(go.Bar(
        x=df['amount'],
        y=df['label'],
        orientation='h',
        marker=dict(
            color=colours,
            line=dict(color='rgba(0,0,0,0)', width=0)
        ),
        text=[f'₹{v:,.0f}' for v in df['amount']],
        textposition='outside',
        textfont=dict(size=10, color='#8B949E'),
        hovertemplate='<b>%{y}</b><br>₹%{x:,.0f}<extra></extra>'
    ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E6EDF3', family='Inter'),
        height=max(250, len(df) * 35),
        margin=dict(t=10, b=10, l=10, r=80),
        xaxis=dict(
            gridcolor='#21262D',
            tickprefix='₹',
            tickfont=dict(size=9),
            showgrid=True
        ),
        yaxis=dict(
            tickfont=dict(size=10),
            showgrid=False
        ),
        showlegend=False,
        bargap=0.3
    )

    return fig


def plot_income_vs_expense(summary):
    """
    Simple bar comparison — income vs total spend
    """
    categories = ['💰 Income', '💸 Spent', '🏦 Saved']
    values = [
        summary['total_income'],
        summary['total_spent'],
        max(summary['net'], 0)
    ]
    colours = ['#3FB950', '#F85149', '#58A6FF']

    fig = go.Figure(go.Bar(
        x=categories,
        y=values,
        marker=dict(color=colours, line=dict(color='rgba(0,0,0,0)')),
        text=[f'₹{v:,.0f}' for v in values],
        textposition='outside',
        textfont=dict(size=11, color='#E6EDF3'),
        hovertemplate='<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>'
    ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E6EDF3', family='Inter'),
        height=240,
        margin=dict(t=30, b=10, l=50, r=20),
        xaxis=dict(showgrid=False, tickfont=dict(size=11)),
        yaxis=dict(
            gridcolor='#21262D',
            tickprefix='₹',
            tickfont=dict(size=9),
            showgrid=True
        ),
        showlegend=False,
        bargap=0.4
    )

    return fig


def plot_day_of_week(df):
    """
    Bar chart showing which days you spend most
    """
    if 'day_of_week' not in df.columns:
        return None

    debits = df[df['type'] == 'Debit']
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    day_spend = debits.groupby('day_of_week')['amount_abs'].sum().reindex(day_order, fill_value=0)

    max_day = day_spend.idxmax()
    colours = ['#FF9900' if d == max_day else '#58A6FF' for d in day_order]

    fig = go.Figure(go.Bar(
        x=day_order,
        y=day_spend.values,
        marker=dict(color=colours),
        text=[f'₹{v:,.0f}' for v in day_spend.values],
        textposition='outside',
        textfont=dict(size=9, color='#8B949E'),
        hovertemplate='<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>'
    ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E6EDF3', family='Inter'),
        height=220,
        margin=dict(t=20, b=10, l=50, r=20),
        xaxis=dict(showgrid=False, tickfont=dict(size=9)),
        yaxis=dict(
            gridcolor='#21262D',
            tickprefix='₹',
            tickfont=dict(size=9)
        ),
        showlegend=False,
        bargap=0.3
    )

    return fig