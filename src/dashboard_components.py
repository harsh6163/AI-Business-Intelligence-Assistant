"""
Dashboard Components
NexusBI AI
"""

import streamlit as st
from datetime import datetime


# ==========================================================
# PAGE HEADER
# ==========================================================

def page_header(title, subtitle=""):

    st.markdown(
        f"""
        <h1 style="margin-bottom:0;">
            {title}
        </h1>

        <p style="
        color:#6B7280;
        font-size:16px;
        margin-top:4px;
        ">
            {subtitle}
        </p>
        """,
        unsafe_allow_html=True
    )


# ==========================================================
# SECTION HEADER
# ==========================================================

def section_header(title):

    st.markdown(
        f"""
        <h3 style="
        border-left:6px solid #2563EB;
        padding-left:12px;
        margin-top:15px;
        ">
            {title}
        </h3>
        """,
        unsafe_allow_html=True
    )


# ==========================================================
# DIVIDER
# ==========================================================

def divider():

    st.markdown("---")


# ==========================================================
# FORMAT VALUES
# ==========================================================

def format_value(value):

    if value is None:
        return "N/A"

    if isinstance(value, int):
        return f"{value:,}"

    if isinstance(value, float):

        if abs(value) >= 1_000_000:
            return f"${value/1_000_000:.2f}M"

        elif abs(value) >= 1_000:
            return f"${value/1_000:.1f}K"

        else:
            return f"${value:,.2f}"

    return str(value)


# ==========================================================
# KPI CARD
# ==========================================================

def kpi_card(

    title,

    value,

    icon="📊",

    color="#2563EB"

):

    value = format_value(value)

    time = datetime.now().strftime("%H:%M")

    st.markdown(
        f"""
<div style="
background:linear-gradient(135deg,{color},#111827);
border-radius:18px;
padding:20px;
color:white;
box-shadow:0 8px 20px rgba(0,0,0,.15);
margin-bottom:12px;
">

<div style="
font-size:15px;
opacity:.9;
font-weight:600;
">

{icon} {title}

</div>

<div style="
font-size:32px;
font-weight:700;
margin-top:10px;
">

{value}

</div>

<div style="
margin-top:14px;
display:flex;
justify-content:space-between;
font-size:12px;
opacity:.85;
">

<span>● Live</span>

<span>{time}</span>

</div>

</div>
""",
        unsafe_allow_html=True
    )

# ==========================================================
# METRIC ROW
# ==========================================================

def metric_row(kpis):

    colors = [
        "#2563EB",
        "#10B981",
        "#F59E0B",
        "#8B5CF6",
        "#EF4444",
        "#06B6D4",
        "#EC4899",
        "#6366F1"
    ]

    icons = [
        "💰",
        "📈",
        "🛒",
        "👥",
        "📦",
        "📊",
        "⭐",
        "⚡"
    ]

    cols = st.columns(len(kpis))

    for i, (name, value) in enumerate(kpis.items()):

        with cols[i]:

            kpi_card(
                title=name,
                value=value,
                icon=icons[i % len(icons)],
                color=colors[i % len(colors)]
            )


# ==========================================================
# DATASET SUMMARY
# ==========================================================

def dataset_summary(df):

    summary = {

        "Rows": len(df),

        "Columns": len(df.columns),

        "Missing": int(df.isna().sum().sum()),

        "Duplicates": int(df.duplicated().sum())

    }

    metric_row(summary)


# ==========================================================
# AI INSIGHT
# ==========================================================

def ai_insight(text):

    st.markdown(
        f"""
<div style="background:linear-gradient(135deg,#F8FAFC,#E0F2FE);
padding:18px;
border-left:6px solid #2563EB;
border-radius:15px;
margin:12px 0;
box-shadow:0 4px 12px rgba(0,0,0,0.08);">

<h4 style="margin:0 0 10px 0;">
🤖 NexusBI AI Insight
</h4>

<p style="margin:0;font-size:16px;line-height:1.6;color:#111827;">
{text}
</p>

</div>
""",
        unsafe_allow_html=True
)


# ==========================================================
# INFO BOX
# ==========================================================

def info_box(message):

    st.info(message)


# ==========================================================
# SUCCESS BOX
# ==========================================================

def success_box(message):

    st.success(message)


# ==========================================================
# WARNING BOX
# ==========================================================

def warning_box(message):

    st.warning(message)


# ==========================================================
# ERROR BOX
# ==========================================================

def error_box(message):

    st.error(message)


# ==========================================================
# FOOTER
# ==========================================================

def footer():

    st.markdown("---")

    st.caption(
        "🚀 NexusBI AI • AI Powered Business Intelligence Dashboard"
    )