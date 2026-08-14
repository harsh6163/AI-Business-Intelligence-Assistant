"""
=========================================================
Forecasting Components
NexusBI AI
Forecasting UI
=========================================================
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.forecasting_engine import (
    detect_date_columns,
    detect_numeric_columns,
    run_forecast,
    forecast_to_csv
)


# =========================================================
# FORMAT VALUE
# =========================================================

def format_forecast_value(value):

    if value is None:
        return "N/A"

    try:

        value = float(value)

        if abs(value) >= 1_000_000:
            return f"{value / 1_000_000:.2f}M"

        if abs(value) >= 1_000:
            return f"{value / 1_000:.2f}K"

        return f"{value:,.2f}"

    except Exception:

        return str(value)


# =========================================================
# FORECAST CHART
# =========================================================

def show_forecast_chart(
    historical,
    forecast,
    target_column
):

    fig = go.Figure()

    # -----------------------------------------------------
    # Historical data
    # -----------------------------------------------------

    fig.add_trace(
        go.Scatter(
            x=historical["Date"],
            y=historical["Actual"],
            mode="lines+markers",
            name="Historical",
            hovertemplate=(
                "<b>Date:</b> %{x|%d %b %Y}"
                "<br><b>Actual:</b> %{y:,.2f}"
                "<extra></extra>"
            )
        )
    )

    # -----------------------------------------------------
    # Forecast data
    # -----------------------------------------------------

    fig.add_trace(
        go.Scatter(
            x=forecast["Date"],
            y=forecast["Forecast"],
            mode="lines+markers",
            name="Forecast",
            line=dict(
                dash="dash"
            ),
            hovertemplate=(
                "<b>Date:</b> %{x|%d %b %Y}"
                "<br><b>Forecast:</b> %{y:,.2f}"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(

        title=f"📈 {target_column} Forecast",

        xaxis_title="Date",

        yaxis_title=target_column,

        hovermode="x unified",

        template="plotly_white",

        height=500,

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),

        margin=dict(
            l=20,
            r=20,
            t=70,
            b=20
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =========================================================
# HISTORICAL CHART
# =========================================================

def show_historical_chart(
    historical,
    target_column
):

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=historical["Date"],
            y=historical["Actual"],
            mode="lines+markers",
            name="Historical",
            hovertemplate=(
                "<b>Date:</b> %{x|%d %b %Y}"
                "<br><b>Value:</b> %{y:,.2f}"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(

        title=f"📊 Historical {target_column}",

        xaxis_title="Date",

        yaxis_title=target_column,

        hovermode="x unified",

        template="plotly_white",

        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =========================================================
# FORECAST METRICS
# =========================================================

def show_forecast_metrics(statistics):

    st.subheader("📊 Forecast Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Historical Periods",
            statistics.get(
                "Historical Periods",
                0
            )
        )

    with col2:

        st.metric(
            "Forecast Periods",
            statistics.get(
                "Forecast Periods",
                0
            )
        )

    with col3:

        st.metric(
            "Historical Average",
            format_forecast_value(
                statistics.get(
                    "Historical Average"
                )
            )
        )

    with col4:

        st.metric(
            "Forecast Average",
            format_forecast_value(
                statistics.get(
                    "Forecast Average"
                )
            )
        )

    st.markdown("")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Last Actual",
            format_forecast_value(
                statistics.get(
                    "Last Actual Value"
                )
            )
        )

    with col2:

        st.metric(
            "First Forecast",
            format_forecast_value(
                statistics.get(
                    "First Forecast Value"
                )
            )
        )

    with col3:

        st.metric(
            "Forecast Minimum",
            format_forecast_value(
                statistics.get(
                    "Forecast Minimum"
                )
            )
        )

    with col4:

        change = statistics.get(
            "Forecast Change %",
            0
        )

        st.metric(
            "Forecast Change",
            f"{change:.2f}%"
        )


# =========================================================
# FORECAST INSIGHTS
# =========================================================

def show_forecast_insights(insights):

    st.subheader("💡 Forecast Insights")

    if not insights:

        st.info(
            "No automatic forecast insights are available."
        )

        return

    for insight in insights:

        st.markdown(
            f"""
            <div style="
                background:#FFFFFF;
                color:#1E293B;
                border-left:6px solid #2563EB;
                padding:18px;
                border-radius:15px;
                margin-bottom:12px;
                box-shadow:0 6px 18px rgba(0,0,0,.08);
                font-size:15px;
                line-height:1.6;
            ">
                🔎
                <span style="color:#1E293B;">
                    {insight}
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )


# =========================================================
# FORECAST TABLE
# =========================================================

def show_forecast_table(forecast):

    st.subheader("🔮 Forecast Values")

    display_df = forecast.copy()

    display_df["Date"] = pd.to_datetime(
        display_df["Date"]
    ).dt.strftime(
        "%d %b %Y"
    )

    display_df["Forecast"] = display_df[
        "Forecast"
    ].round(2)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# MAIN FORECASTING PAGE
# =========================================================

def show_forecasting(df):

    st.title("📉 Forecasting")

    st.markdown(
        """
        Predict future values from your historical
        time-series data using automatic forecasting.
        """
    )

    # =====================================================
    # VALIDATE DATASET
    # =====================================================

    if df is None:

        st.warning(
            "⚠️ Please upload a dataset first."
        )

        return

    if df.empty:

        st.warning(
            "⚠️ The uploaded dataset is empty."
        )

        return

    # =====================================================
    # DETECT COLUMNS
    # =====================================================

    date_columns = detect_date_columns(df)

    numeric_columns = detect_numeric_columns(df)

    # =====================================================
    # NO DATE COLUMN
    # =====================================================

    if not date_columns:

        st.error(
            """
            ❌ No suitable date column was detected.

            Forecasting requires a column containing dates
            or timestamps.
            """
        )

        st.info(
            """
            💡 Examples of supported date column names:

            Date, Order Date, Invoice Date, Created Date,
            Timestamp, Transaction Date, Month, etc.
            """
        )

        return

    # =====================================================
    # NO NUMERIC COLUMN
    # =====================================================

    if not numeric_columns:

        st.error(
            """
            ❌ No numeric columns were found.

            Forecasting requires at least one numeric
            column to predict.
            """
        )

        return

    # =====================================================
    # CONFIGURATION
    # =====================================================

    st.subheader("⚙️ Forecast Configuration")

    col1, col2 = st.columns(2)

    with col1:

        date_column = st.selectbox(
            "📅 Date Column",
            date_columns,
            key="forecast_date_column"
        )

    with col2:

        target_column = st.selectbox(
            "🎯 Target Column",
            numeric_columns,
            key="forecast_target_column"
        )

    col1, col2, col3 = st.columns(3)

    with col1:

        frequency_label = st.selectbox(
            "📆 Forecast Frequency",
            [
                "Monthly",
                "Weekly",
                "Daily"
            ],
            index=0,
            key="forecast_frequency"
        )

    with col2:

        periods = st.number_input(
            "🔮 Future Periods",
            min_value=1,
            max_value=60,
            value=6,
            step=1,
            key="forecast_periods"
        )

    with col3:

        method = st.selectbox(
            "🧠 Forecast Method",
            [
                "Linear Trend",
                "Moving Average"
            ],
            key="forecast_method"
        )

    # =====================================================
    # FREQUENCY MAPPING
    # =====================================================

    frequency_map = {
        "Monthly": "ME",
        "Weekly": "W",
        "Daily": "D"
    }

    frequency = frequency_map[
        frequency_label
    ]

    # =====================================================
    # RUN FORECAST
    # =====================================================

    st.markdown("")

    run_button = st.button(
        "🚀 Generate Forecast",
        type="primary",
        use_container_width=True,
        key="generate_forecast"
    )

    if not run_button:

        st.info(
            """
            👆 Select your date column, target column,
            forecast frequency and method, then click
            **Generate Forecast**.
            """
        )

        return

    # =====================================================
    # FORECAST EXECUTION
    # =====================================================

    with st.spinner(
        "🧠 Analyzing historical data and generating forecast..."
    ):

        try:

            result = run_forecast(

                df=df,

                date_column=date_column,

                target_column=target_column,

                frequency=frequency,

                periods=int(periods),

                method=method
            )

        except Exception as e:

            st.error(
                f"❌ Forecasting failed: {str(e)}"
            )

            return

    # =====================================================
    # SAVE RESULT
    # =====================================================

    st.session_state.forecast_result = result

    # =====================================================
    # RESULTS
    # =====================================================

    st.success(
        "✅ Forecast generated successfully!"
    )

    historical = result["historical"]

    forecast = result["forecast"]

    statistics = result["statistics"]

    insights = result["insights"]

    # =====================================================
    # METRICS
    # =====================================================

    show_forecast_metrics(
        statistics
    )

    st.divider()

    # =====================================================
    # FORECAST CHART
    # =====================================================

    show_forecast_chart(
        historical,
        forecast,
        target_column
    )

    st.divider()

    # =====================================================
    # INSIGHTS
    # =====================================================

    show_forecast_insights(
        insights
    )

    st.divider()

    # =====================================================
    # FORECAST TABLE
    # =====================================================

    show_forecast_table(
        forecast
    )

    # =====================================================
    # DOWNLOAD
    # =====================================================

    st.divider()

    st.subheader(
        "📥 Export Forecast"
    )

    csv_data = forecast_to_csv(
        historical,
        forecast
    )

    st.download_button(

        label="📥 Download Forecast CSV",

        data=csv_data,

        file_name="nexusbi_forecast.csv",

        mime="text/csv",

        use_container_width=True,

        key="download_forecast"
    )