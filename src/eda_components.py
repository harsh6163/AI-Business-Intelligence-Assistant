"""
=========================================================
EDA Components
NexusBI AI
=========================================================

Robust, dataset-agnostic Streamlit EDA components.

Goals:
- Work with numeric, categorical, boolean, datetime and mixed datasets.
- Never assume a column contains valid values.
- Avoid PyArrow errors through safe_dataframe().
- Avoid optional statsmodels dependencies.
- Keep existing function names compatible with eda.py.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from src.dataframe_utils import safe_dataframe


# =========================================================
# INTERNAL HELPERS
# =========================================================

def _numeric_columns(df):
    """Return numeric columns, excluding completely unusable columns."""
    if df is None or not isinstance(df, pd.DataFrame):
        return []

    return list(
        df.select_dtypes(include=np.number).columns
    )


def _categorical_columns(df):
    """Return categorical/text/boolean columns."""
    if df is None or not isinstance(df, pd.DataFrame):
        return []

    return list(
        df.select_dtypes(
            include=["object", "category", "string", "bool"]
        ).columns
    )


def _safe_chart(fig, key=None, height=None):
    """Render Plotly chart consistently without optional dependencies."""
    if fig is None:
        return

    if height:
        fig.update_layout(height=height)

    fig.update_layout(
        margin=dict(l=45, r=25, t=60, b=45),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "responsive": True,
        },
        key=key,
    )


def _unique_widget_key(base, column=None):
    """Create stable keys for Streamlit widgets."""
    if column is None:
        return base
    return f"{base}_{str(column)}"


# =========================================================
# PAGE HEADER
# =========================================================

def eda_header():

    st.title("📈 Exploratory Data Analysis")

    st.caption(
        "Explore distributions, categories, relationships, "
        "data quality, and patterns in your dataset."
    )

    st.divider()


# =========================================================
# OVERVIEW CARDS
# =========================================================

def show_overview_cards(overview):

    overview = overview or {}

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "Rows",
            f"{int(overview.get('rows', 0)):,}"
        )

    with c2:
        st.metric(
            "Columns",
            f"{int(overview.get('columns', 0)):,}"
        )

    with c3:
        st.metric(
            "Numeric Columns",
            int(overview.get("numeric_columns", 0))
        )

    with c4:
        st.metric(
            "Categorical Columns",
            int(overview.get("categorical_columns", 0))
        )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Missing Values",
            f"{int(overview.get('missing_values', 0)):,}"
        )

    with c2:
        st.metric(
            "Duplicate Rows",
            f"{int(overview.get('duplicate_rows', 0)):,}"
        )

    with c3:
        st.metric(
            "Date Columns",
            int(overview.get("datetime_columns", 0))
        )


# =========================================================
# DATASET INFORMATION
# =========================================================

def show_column_information(column_information):

    st.subheader("🔍 Column Information")

    if (
        column_information is None
        or not isinstance(column_information, pd.DataFrame)
        or column_information.empty
    ):
        st.info("No column information available.")
        return

    safe_dataframe(
        column_information.copy(),
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# NUMERIC STATISTICS
# =========================================================

def show_numeric_statistics(numeric_statistics):

    st.subheader("🔢 Numeric Statistics")

    if (
        numeric_statistics is None
        or not isinstance(numeric_statistics, pd.DataFrame)
        or numeric_statistics.empty
    ):
        st.info(
            "No numeric columns are available "
            "for statistical analysis."
        )
        return

    safe_dataframe(
        numeric_statistics.copy(),
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# CATEGORICAL SUMMARY
# =========================================================

def show_categorical_summary(categorical_summary):

    st.subheader("🏷️ Categorical Analysis")

    if (
        categorical_summary is None
        or not isinstance(categorical_summary, pd.DataFrame)
        or categorical_summary.empty
    ):
        st.info("No categorical columns were detected.")
        return

    safe_dataframe(
        categorical_summary.copy(),
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# DISTRIBUTION CHART
# =========================================================

def show_distribution_chart(df):

    st.subheader("📊 Numeric Distribution")

    numeric_columns = _numeric_columns(df)

    if not numeric_columns:
        st.info("No numeric columns available.")
        return

    selected_column = st.selectbox(
        "Select a numeric column",
        numeric_columns,
        key="eda_distribution_column"
    )

    values = pd.to_numeric(
        df[selected_column],
        errors="coerce"
    ).dropna()

    if values.empty:
        st.warning(
            "No valid numeric values are available for this column."
        )
        return

    chart_df = pd.DataFrame({
        selected_column: values
    })

    # No trendline/OLS is used here, so statsmodels is NOT required.
    fig = px.histogram(
        chart_df,
        x=selected_column,
        marginal="box",
        title=f"Distribution of {selected_column}",
        nbins=min(40, max(10, int(np.sqrt(len(chart_df)))))
    )

    _safe_chart(
        fig,
        key="eda_distribution_chart",
        height=450
    )


# =========================================================
# CATEGORY CHART
# =========================================================

def show_category_chart(df):

    st.subheader("📊 Category Distribution")

    categorical_columns = _categorical_columns(df)

    if not categorical_columns:
        st.info("No categorical columns available.")
        return

    selected_column = st.selectbox(
        "Select a categorical column",
        categorical_columns,
        key="eda_category_column"
    )

    series = df[selected_column]

    # Convert to string only for chart preparation.
    # Missing values get an explicit label.
    chart_series = series.astype("string").fillna("Missing")

    counts = (
        chart_series
        .value_counts(dropna=False)
        .head(15)
        .rename_axis("Category")
        .reset_index(name="Count")
    )

    if counts.empty:
        st.info("No category values are available.")
        return

    fig = px.bar(
        counts,
        x="Category",
        y="Count",
        title=f"Top Categories in {selected_column}",
    )

    fig.update_layout(
        xaxis_tickangle=-45
    )

    _safe_chart(
        fig,
        key="eda_category_chart",
        height=450
    )


# =========================================================
# CORRELATION HEATMAP
# =========================================================

def show_correlation_chart(df):

    st.subheader("🔗 Correlation Analysis")

    numeric_columns = _numeric_columns(df)

    if len(numeric_columns) < 2:
        st.info(
            "At least two numeric columns are required "
            "for correlation analysis."
        )
        return

    numeric_df = df[numeric_columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    # Remove completely empty numeric columns.
    numeric_df = numeric_df.dropna(
        axis=1,
        how="all"
    )

    if numeric_df.shape[1] < 2:
        st.info(
            "At least two usable numeric columns are required "
            "for correlation analysis."
        )
        return

    correlation = numeric_df.corr()

    if correlation.empty:
        st.info("Correlation could not be calculated.")
        return

    fig = px.imshow(
        correlation,
        text_auto=".2f",
        aspect="auto",
        title="Numeric Correlation Matrix",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
    )

    _safe_chart(
        fig,
        key="eda_correlation_chart",
        height=600
    )


# =========================================================
# SCATTER PLOT
# =========================================================

def show_scatter_chart(df):

    st.subheader("🔗 Relationship Between Variables")

    numeric_columns = _numeric_columns(df)

    if len(numeric_columns) < 2:
        st.info(
            "At least two numeric columns are required."
        )
        return

    c1, c2 = st.columns(2)

    with c1:
        x_column = st.selectbox(
            "X-axis",
            numeric_columns,
            key="eda_scatter_x"
        )

    with c2:
        y_options = [
            column
            for column in numeric_columns
            if column != x_column
        ]

        y_column = st.selectbox(
            "Y-axis",
            y_options,
            key="eda_scatter_y"
        )

    chart_df = df[
        [x_column, y_column]
    ].copy()

    chart_df[x_column] = pd.to_numeric(
        chart_df[x_column],
        errors="coerce"
    )

    chart_df[y_column] = pd.to_numeric(
        chart_df[y_column],
        errors="coerce"
    )

    chart_df = chart_df.dropna()

    if chart_df.empty:
        st.warning(
            "No valid numeric pairs are available "
            "for this relationship."
        )
        return

    # Limit visual rendering for extremely large datasets.
    # This does not modify the actual dataset.
    if len(chart_df) > 10000:
        chart_df = chart_df.sample(
            n=10000,
            random_state=42
        )
        st.caption(
            "Showing a random sample of 10,000 points "
            "for faster visualization."
        )

    fig = px.scatter(
        chart_df,
        x=x_column,
        y=y_column,
        title=f"{y_column} vs {x_column}",
        opacity=0.7,
    )

    _safe_chart(
        fig,
        key="eda_scatter_chart",
        height=500
    )


# =========================================================
# DATE ANALYSIS
# =========================================================

def show_date_analysis(df, date_columns):

    st.subheader("📅 Date / Time Analysis")

    if not date_columns:
        st.info("No date/time columns were detected.")
        return

    valid_date_columns = [
        column
        for column in date_columns
        if column in df.columns
    ]

    if not valid_date_columns:
        st.info("No usable date/time columns were detected.")
        return

    selected_column = st.selectbox(
        "Select date column",
        valid_date_columns,
        key="eda_date_column"
    )

    date_series = pd.to_datetime(
        df[selected_column],
        errors="coerce"
    )

    valid_dates = date_series.dropna()

    if valid_dates.empty:
        st.warning("No valid dates were found.")
        return

    date_df = pd.DataFrame({
        "Date": valid_dates
    })

    # Use daily aggregation. For large datasets this keeps the
    # chart compact without changing the source dataframe.
    daily = (
        date_df
        .groupby("Date")
        .size()
        .reset_index(name="Count")
        .sort_values("Date")
    )

    if daily.empty:
        st.info("No time-series observations are available.")
        return

    fig = px.line(
        daily,
        x="Date",
        y="Count",
        title=f"Records Over Time — {selected_column}",
        markers=len(daily) <= 100,
    )

    _safe_chart(
        fig,
        key="eda_date_chart",
        height=450
    )


# =========================================================
# AUTOMATIC INSIGHTS
# =========================================================

def show_eda_insights(insights):

    st.subheader("💡 Automatic EDA Insights")

    if not insights:
        st.info(
            "No automatic insights could be generated."
        )
        return

    for index, insight in enumerate(insights):

        with st.container(border=True):
            st.markdown("**🔎 Insight**")
            st.write(str(insight))


# =========================================================
# DATA PREVIEW
# =========================================================

def show_data_preview(df):

    st.subheader("📄 Dataset Preview")

    if df is None or not isinstance(df, pd.DataFrame):
        st.info("No data available for preview.")
        return

    if df.empty:
        st.info("Dataset is empty.")
        return

    # safe_dataframe is intentionally used here because mixed
    # object/category data can otherwise cause PyArrow conversion
    # errors inside Streamlit.
    preview = df.head(20).copy()

    safe_dataframe(
        preview,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# DOWNLOAD STATISTICS
# =========================================================

def download_numeric_statistics(numeric_statistics):

    if (
        numeric_statistics is None
        or not isinstance(numeric_statistics, pd.DataFrame)
        or numeric_statistics.empty
    ):
        return

    csv = numeric_statistics.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Numeric Statistics",
        data=csv,
        file_name="eda_numeric_statistics.csv",
        mime="text/csv",
        use_container_width=True,
        key="eda_download_numeric_statistics"
    )