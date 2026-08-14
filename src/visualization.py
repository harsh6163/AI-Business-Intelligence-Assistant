"""
Visualization Module
AI Business Intelligence Assistant
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =====================================================
# Missing Values Chart
# =====================================================

def plot_missing_values(missing_df):

    if missing_df.empty:
        st.success("🎉 No missing values found!")
        return

    fig = px.bar(
        missing_df,
        x="Column",
        y="Missing Values",
        color="Missing Values",
        text="Missing Values",
        title="Missing Values by Column"
    )

    fig.update_layout(
        xaxis_title="Columns",
        yaxis_title="Missing Values",
        height=500
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# Data Type Pie Chart
# =====================================================

def plot_data_types(dtype_df):

    fig = px.pie(
        dtype_df,
        names="Data Type",
        values="Count",
        hole=0.45,
        title="Data Type Distribution"
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# Correlation Heatmap
# =====================================================

def plot_correlation(df):

    numeric_df = df.select_dtypes(include="number")

    if numeric_df.shape[1] < 2:
        st.info("Not enough numeric columns.")
        return

    corr = numeric_df.corr(numeric_only=True)

    fig = px.imshow(
        corr,
        text_auto=".2f",
        aspect="auto",
        title="Correlation Heatmap"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# Numeric Distribution
# =====================================================

def plot_distribution(df):

    numeric = df.select_dtypes(include="number").columns

    if len(numeric) == 0:
        return

    column = st.selectbox(
        "Select Numeric Column",
        numeric
    )

    fig = px.histogram(
        df,
        x=column,
        nbins=30,
        title=f"{column} Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# Quality Score Gauge
# =====================================================

def plot_quality_gauge(score):

    fig = go.Figure(go.Indicator(

        mode="gauge+number",

        value=score,

        title={"text": "Data Quality Score"},

        gauge={
            "axis": {"range": [0, 100]},

            "bar": {"thickness": 0.3},

            "steps": [

                {"range": [0, 50], "color": "#ff4b4b"},

                {"range": [50, 80], "color": "#ffa500"},

                {"range": [80, 100], "color": "#00cc96"}

            ]
        }
    ))

    fig.update_layout(height=350)

    st.plotly_chart(
        fig,
        use_container_width=True
    )