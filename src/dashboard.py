"""
Executive Dashboard
NexusBI AI
"""

import pandas as pd
import streamlit as st

from src.kpi_engine import KPIEngine
from src.chart_builder import ChartBuilder
from src.filter_engine import FilterEngine
from src.insight_engine import InsightEngine
from src.dataframe_utils import safe_dataframe
from src.currency import (
    currency_code_from_label,
    get_exchange_rate,
    format_currency,
)

from src.dashboard_components import (
    page_header,
    section_header,
    divider,
    metric_row,
    dataset_summary,
    ai_insight
)


# ==========================================================
# Currency helpers
# ==========================================================

def _currency_settings():
    """Read currency settings without changing the uploaded dataframe."""
    source_label = st.session_state.get("source_currency", "USD ($)")
    display_label = st.session_state.get(
        "currency",
        source_label,
    )
    decimals = int(
        st.session_state.get(
            "decimal_precision",
            2,
        )
    )

    source = currency_code_from_label(source_label)
    display = currency_code_from_label(display_label)

    try:
        rate, rate_date = get_exchange_rate(
            source,
            display,
        )
    except Exception:
        rate, rate_date = 1.0, None

    return source, display, rate, rate_date, decimals


def _money_value(value, rate):
    """Convert one numeric monetary value for display."""
    try:
        if pd.isna(value):
            return value
        return float(value) * rate
    except (TypeError, ValueError):
        return value


def _convert_chart_values(df, money_columns, rate):
    """
    Create a display-only copy for financial charts.

    The original filtered_df is never modified, so AI/EDA calculations
    continue to use the source dataset values.
    """
    display_df = df.copy()

    for column in money_columns:
        if column in display_df.columns:
            numeric = pd.to_numeric(
                display_df[column],
                errors="coerce",
            )
            display_df[column] = numeric * rate

    return display_df


# ==========================================================
# Dashboard Display Helpers
# ==========================================================

def _render_chart(fig, key=None):
    """
    Render a Plotly figure using the user's Dashboard chart-style setting.

    Interactive = normal interactive Plotly controls.
    Minimal = cleaner visual with less visual chrome.
    Detailed = keeps the full interactive presentation and legend.
    """
    if fig is None:
        return

    style = st.session_state.get(
        "chart_style",
        "Interactive"
    )

    if style == "Minimal":
        fig.update_layout(
            margin=dict(l=20, r=20, t=45, b=20),
            showlegend=False,
        )
        fig.update_xaxes(showgrid=False)
        fig.update_yaxes(showgrid=False)

        config = {
            "displayModeBar": False,
            "responsive": True,
        }

    elif style == "Detailed":
        fig.update_layout(
            margin=dict(l=60, r=30, t=60, b=55),
            hovermode="closest",
        )
        config = {
            "displayModeBar": True,
            "responsive": True,
        }

    else:
        fig.update_layout(
            margin=dict(l=40, r=25, t=50, b=45),
        )
        config = {
            "displayModeBar": True,
            "responsive": True,
        }

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=config,
        key=key,
    )


def _money_columns_from_detection(
    sales_col,
    profit_col,
    quantity_col,
):
    """
    Return only columns that represent monetary values.
    Quantity is deliberately excluded.
    """
    return [
        col
        for col in [sales_col, profit_col]
        if col is not None
    ]


# ==========================================================
# Dashboard
# ==========================================================

def show_dashboard(df, uploaded_file=None):

    # ------------------------------------------------------
    # Validation
    # ------------------------------------------------------

    if df is None or df.empty:

        st.warning("Please upload a dataset first.")

        return

    # ------------------------------------------------------
    # Header
    # ------------------------------------------------------

    page_header(

        "📊 Executive Business Dashboard",

        "AI Powered Business Intelligence"

    )

    # ------------------------------------------------------
    # Sidebar Filters
    # ------------------------------------------------------

    filters = FilterEngine(df)

    filtered_df = filters.show_filters()

    if filtered_df.empty:

        st.error("No records available after applying filters.")

        return

    # ------------------------------------------------------
    # Currency Display Settings
    # ------------------------------------------------------

    source_currency, display_currency, fx_rate, fx_date, decimals = (
        _currency_settings()
    )

    # Financial columns are detected below. Keep the source dataframe
    # untouched and create a display-only copy after detection.
    # ------------------------------------------------------
    # Engines
    # ------------------------------------------------------

    kpi = KPIEngine(filtered_df)

    charts = ChartBuilder(filtered_df)

    insights = InsightEngine(filtered_df)

    # ------------------------------------------------------
    # Dataset Summary
    # ------------------------------------------------------

    section_header("Dataset Summary")

    dataset_summary(filtered_df)

    divider()

    # ------------------------------------------------------
    # Executive KPIs
    # ------------------------------------------------------

    section_header("Executive KPIs")

    kpi_values = kpi.get_kpis()

    # Convert only monetary KPI values for display.
    # KPIEngine's original values remain unchanged.
    if isinstance(kpi_values, dict):
        converted_kpis = {}
        monetary_keywords = (
            "sales",
            "revenue",
            "profit",
            "amount",
            "income",
            "cost",
            "price",
            "value",
        )

        for key, value in kpi_values.items():
            key_text = str(key).lower()

            if any(word in key_text for word in monetary_keywords):
                if isinstance(value, (int, float)):
                    converted_kpis[key] = format_currency(
                        _money_value(value, fx_rate),
                        display_currency,
                        decimals,
                    )
                else:
                    converted_kpis[key] = value
            else:
                converted_kpis[key] = value

        metric_row(converted_kpis)
    else:
        metric_row(kpi_values)

    divider()

    # ------------------------------------------------------
    # Automatic Column Detection
    # ------------------------------------------------------

    def detect_column(keywords):

        for keyword in keywords:

            for col in filtered_df.columns:

                if keyword.lower() in col.lower():

                    return col

        return None

    sales_col = detect_column(

        [

            "sales",

            "revenue",

            "amount"

        ]

    )

    profit_col = detect_column(

        [

            "profit",

            "margin"

        ]

    )

    quantity_col = detect_column(

        [

            "quantity",

            "qty"

        ]

    )

    category_col = detect_column(

        [

            "category",

            "segment",

            "type"

        ]

    )

    product_col = detect_column(

        [

            "product",

            "item"

        ]

    )

    customer_col = detect_column(

        [

            "customer",

            "client"

        ]

    )

    region_col = detect_column(

        [

            "region",

            "state",

            "city",

            "country"

        ]

    )

    date_col = None

    for col in filtered_df.columns:

        try:

            pd.to_datetime(

                filtered_df[col],

                errors="raise"

            )

            date_col = col

            break

        except:

            continue

    # ------------------------------------------------------
    # Currency-aware display dataframe
    # ------------------------------------------------------

    financial_columns = _money_columns_from_detection(
        sales_col,
        profit_col,
        quantity_col,
    )

    chart_df = _convert_chart_values(
        filtered_df,
        financial_columns,
        fx_rate,
    )

    # Rebuild the chart engine only for display conversion.
    # KPIEngine and InsightEngine continue using original values.
    charts_display = ChartBuilder(chart_df)

    if source_currency != display_currency:
        st.caption(
            f"💱 Financial values displayed in {display_currency} "
            f"using {source_currency} → {display_currency} "
            f"reference rate"
            + (f" dated {fx_date}." if fx_date else ".")
        )

    # ======================================================
    # Sales Trend
    # ======================================================

    if date_col and sales_col:

        section_header("📈 Sales Trend")

        try:

            fig = charts_display.time_series(

                date_col,

                sales_col

            )

            st.plotly_chart(

                fig,

                use_container_width=True

            )

        except Exception as e:

            st.warning(f"Unable to generate Sales Trend: {e}")

        divider()

    # ======================================================
    # Category Performance
    # ======================================================

    if category_col and sales_col:

        section_header("📊 Category Performance")

        col1, col2 = st.columns(2)

        with col1:

            try:

                fig = charts_display.bar_chart(

                    category_col,

                    sales_col

                )

                st.plotly_chart(

                    fig,

                    use_container_width=True

                )

            except Exception as e:

                st.warning(e)

        with col2:

            try:

                fig = charts_display.pie_chart(

                    category_col,

                    sales_col

                )

                st.plotly_chart(

                    fig,

                    use_container_width=True

                )

            except Exception as e:

                st.warning(e)

        divider()

    # ======================================================
    # Regional Performance
    # ======================================================

    if region_col and sales_col:

        section_header("🌍 Regional Performance")

        try:

            fig = charts_display.horizontal_bar(

                region_col,

                sales_col

            )

            st.plotly_chart(

                fig,

                use_container_width=True

            )

        except Exception as e:

            st.warning(e)

        divider()

    # ======================================================
    # Product Performance
    # ======================================================

    if product_col and sales_col:

        section_header("🏆 Product Performance")

        left, right = st.columns(2)

        with left:

            st.markdown("### 🔝 Top 10 Products")

            try:

                fig = charts_display.top_n(

                    product_col,

                    sales_col,

                    10

                )

                st.plotly_chart(

                    fig,

                    use_container_width=True

                )

            except Exception as e:

                st.warning(e)

        with right:

            st.markdown("### 🔻 Bottom 10 Products")

            try:

                fig = charts_display.bottom_n(

                    product_col,

                    sales_col,

                    10

                )

                st.plotly_chart(

                    fig,

                    use_container_width=True

                )

            except Exception as e:

                st.warning(e)

        divider()

    # ======================================================
    # Profit Analysis
    # ======================================================

    if category_col and profit_col:

        section_header("💰 Profit Analysis")

        try:

            fig = charts_display.bar_chart(

                category_col,

                profit_col

            )

            st.plotly_chart(

                fig,

                use_container_width=True

            )

        except Exception as e:

            st.warning(e)

        divider()

    # ======================================================
    # Quantity Analysis
    # ======================================================

    if category_col and quantity_col:

        section_header("📦 Quantity Sold")

        try:

            fig = charts_display.bar_chart(

                category_col,

                quantity_col

            )

            st.plotly_chart(

                fig,

                use_container_width=True

            )

        except Exception as e:

            st.warning(e)

        divider()

    # ======================================================
    # Correlation Heatmap
    # ======================================================

    numeric_df = filtered_df.select_dtypes(include="number")

    if numeric_df.shape[1] >= 2:

        section_header("🔥 Correlation Heatmap")

        try:

            fig = charts.correlation_heatmap()

            _render_chart(fig)

        except Exception as e:

            st.warning(f"Unable to generate heatmap: {e}")

        divider()

    # ======================================================
    # Treemap
    # ======================================================

    if category_col and sales_col:

        section_header("🌳 Sales Treemap")

        try:

            fig = charts_display.treemap(
                category_col,
                sales_col
            )

            _render_chart(fig)

        except Exception as e:

            st.warning(e)

        divider()

    # ======================================================
    # Sunburst Chart
    # ======================================================

    if category_col and sales_col:

        section_header("☀️ Sales Sunburst")

        try:

            fig = charts_display.sunburst(
                category_col,
                sales_col
            )

            _render_chart(fig)

        except Exception as e:

            st.warning(e)

        divider()

    # ======================================================
    # Distribution Analysis
    # ======================================================

    if sales_col:

        section_header("📊 Sales Distribution")

        left, right = st.columns(2)

        with left:

            try:

                fig = charts_display.histogram(
                    sales_col
                )

                _render_chart(fig)

            except Exception as e:

                st.warning(e)

        with right:

            if category_col:

                try:

                    fig = charts_display.box_plot(
                        category_col,
                        sales_col
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                except Exception as e:

                    st.warning(e)

        divider()

    # ======================================================
    # Scatter Analysis
    # ======================================================

    numeric_cols = charts.numeric_columns()

    if len(numeric_cols) >= 2:

        section_header("📍 Scatter Analysis")

        try:

            fig = charts.scatter_chart(

                numeric_cols[0],

                numeric_cols[1]

            )

            st.plotly_chart(

                fig,

                use_container_width=True

            )

        except Exception as e:

            st.warning(e)

        divider()

    # ======================================================
    # AI Business Insights
    # ======================================================

    section_header("🤖 NexusBI AI Insights")

    try:

        insights_list = insights.get_insights()

        for insight in insights_list:

            ai_insight(insight)

    except Exception as e:

        st.warning(f"Unable to generate insights: {e}")

    divider()

    # ======================================================
    # Geographic Analysis
    # ======================================================

    lat_col = None
    lon_col = None

    for col in filtered_df.columns:

        name = col.lower()

        if "latitude" in name or name == "lat":

            lat_col = col

        if "longitude" in name or name == "lon" or name == "lng":

            lon_col = col

    if lat_col and lon_col:

        section_header("🗺 Geographic Distribution")

        try:

            st.map(

                filtered_df[[lat_col, lon_col]]

                .dropna()

                .rename(

                    columns={

                        lat_col: "lat",

                        lon_col: "lon"

                    }

                )

            )

        except Exception as e:

            st.warning(e)

        divider()

    # ======================================================
    # Dataset Preview
    # ======================================================

    section_header("📄 Dataset Preview")

    with st.expander("View Dataset", expanded=False):

        safe_dataframe(

            filtered_df,

            use_container_width=True,

            hide_index=True

        )

    divider()

    # ======================================================
    # Download Center
    # ======================================================

    section_header("📥 Export Data")

    col1, col2 = st.columns(2)

    with col1:

        csv = filtered_df.to_csv(index=False)

        st.download_button(

            "⬇ Download Filtered CSV",

            data=csv,

            file_name="filtered_dataset.csv",

            mime="text/csv",

            use_container_width=True

        )

    with col2:

        st.download_button(

            "⬇ Download Dataset Summary",

            data=f"""
Rows : {filtered_df.shape[0]}
Columns : {filtered_df.shape[1]}
Missing Values : {filtered_df.isna().sum().sum()}
Duplicate Rows : {filtered_df.duplicated().sum()}
""",

            file_name="dataset_summary.txt",

            use_container_width=True

        )

    divider()

    # ======================================================
    # Dashboard Information
    # ======================================================

    with st.expander("ℹ Dashboard Information"):

        st.markdown(f"""

### Uploaded File

**{uploaded_file.name if uploaded_file else "Unknown"}**

---

### Dataset Shape

- Rows : **{filtered_df.shape[0]:,}**
- Columns : **{filtered_df.shape[1]}**

---

### Numeric Columns

{len(filtered_df.select_dtypes(include='number').columns)}

---

### Categorical Columns

{len(filtered_df.select_dtypes(exclude='number').columns)}

---

### Currency Display

- Source Currency : **{source_currency}**
- Display Currency : **{display_currency}**
- Exchange Rate : **{fx_rate:,.6f}**
- Rate Date : **{fx_date or "Unavailable"}**
- Decimal Precision : **{decimals}**
- Chart Style : **{st.session_state.get("chart_style", "Interactive")}**

""")

    # ======================================================
    # Footer
    # ======================================================

    st.markdown("---")

    st.caption(

        "🚀 NexusBI AI • Enterprise Business Intelligence Platform • Version 2.0"

    )