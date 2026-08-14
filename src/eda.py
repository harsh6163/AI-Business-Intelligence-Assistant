"""
=========================================================
EDA Module
NexusBI AI
=========================================================

Main EDA page controller.

This module intentionally keeps business logic in eda_engine.py
and presentation logic in eda_components.py.
"""

import streamlit as st

from src.eda_engine import run_eda

from src.eda_components import (
    eda_header,
    show_overview_cards,
    show_column_information,
    show_numeric_statistics,
    show_categorical_summary,
    show_distribution_chart,
    show_category_chart,
    show_correlation_chart,
    show_scatter_chart,
    show_date_analysis,
    show_eda_insights,
    show_data_preview,
    download_numeric_statistics,
)


# =========================================================
# INTERNAL HELPERS
# =========================================================

def _get_analysis_value(analysis, key, default):
    """Safely retrieve an EDA result without crashing the UI."""
    if not isinstance(analysis, dict):
        return default

    value = analysis.get(key, default)

    return default if value is None else value


# =========================================================
# MAIN EDA PAGE
# =========================================================

def show_eda(df):

    # -----------------------------------------------------
    # Safety check
    # -----------------------------------------------------

    if df is None:
        st.warning(
            "⚠️ Please upload a dataset first."
        )
        return

    if not hasattr(df, "empty") or df.empty:
        st.warning(
            "⚠️ The uploaded dataset is empty."
        )
        return

    # -----------------------------------------------------
    # Header
    # -----------------------------------------------------

    eda_header()

    # -----------------------------------------------------
    # Run EDA
    # -----------------------------------------------------

    try:
        analysis = run_eda(df)

    except Exception as e:
        st.error(
            "❌ Unable to perform EDA."
        )

        with st.expander("Show technical details"):
            st.exception(e)

        return

    # -----------------------------------------------------
    # Overview
    # -----------------------------------------------------

    st.subheader("📊 Dataset Overview")

    overview = _get_analysis_value(
        analysis,
        "overview",
        {
            "rows": len(df),
            "columns": len(df.columns),
            "numeric_columns": len(
                df.select_dtypes(include="number").columns
            ),
            "categorical_columns": len(
                df.select_dtypes(
                    include=["object", "category", "string", "bool"]
                ).columns
            ),
            "missing_values": int(
                df.isna().sum().sum()
            ),
            "duplicate_rows": int(
                df.duplicated().sum()
            ),
            "datetime_columns": len(
                df.select_dtypes(
                    include=["datetime", "datetimetz"]
                ).columns
            ),
        },
    )

    show_overview_cards(overview)

    st.divider()

    # -----------------------------------------------------
    # Automatic Insights
    # -----------------------------------------------------

    insights = _get_analysis_value(
        analysis,
        "insights",
        [],
    )

    show_eda_insights(insights)

    st.divider()

    # -----------------------------------------------------
    # Dataset Preview
    # -----------------------------------------------------

    show_data_preview(df)

    st.divider()

    # -----------------------------------------------------
    # Column Information
    # -----------------------------------------------------

    column_information = _get_analysis_value(
        analysis,
        "column_information",
        None,
    )

    show_column_information(
        column_information
    )

    st.divider()

    # -----------------------------------------------------
    # Statistical Analysis
    # -----------------------------------------------------

    numeric_statistics = _get_analysis_value(
        analysis,
        "numeric_statistics",
        None,
    )

    show_numeric_statistics(
        numeric_statistics
    )

    download_numeric_statistics(
        numeric_statistics
    )

    st.divider()

    # -----------------------------------------------------
    # Categorical Analysis
    # -----------------------------------------------------

    categorical_summary = _get_analysis_value(
        analysis,
        "categorical_summary",
        None,
    )

    show_categorical_summary(
        categorical_summary
    )

    st.divider()

    # -----------------------------------------------------
    # Visual Analysis
    # -----------------------------------------------------

    st.subheader("📊 Visual Analysis")

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📊 Distribution",
            "🏷️ Categories",
            "🔗 Correlation",
            "📈 Relationships",
        ]
    )

    with tab1:
        try:
            show_distribution_chart(df)
        except Exception as e:
            st.error("Unable to generate the distribution chart.")
            with st.expander("Show technical details"):
                st.exception(e)

    with tab2:
        try:
            show_category_chart(df)
        except Exception as e:
            st.error("Unable to generate the category chart.")
            with st.expander("Show technical details"):
                st.exception(e)

    with tab3:
        try:
            show_correlation_chart(df)
        except Exception as e:
            st.error("Unable to generate the correlation chart.")
            with st.expander("Show technical details"):
                st.exception(e)

    with tab4:
        try:
            show_scatter_chart(df)
        except Exception as e:
            st.error("Unable to generate the relationship chart.")
            with st.expander("Show technical details"):
                st.exception(e)

    st.divider()

    # -----------------------------------------------------
    # Date Analysis
    # -----------------------------------------------------

    date_columns = _get_analysis_value(
        analysis,
        "date_columns",
        [],
    )

    try:
        show_date_analysis(
            df,
            date_columns,
        )
    except Exception as e:
        st.error("Unable to generate the date/time analysis.")
        with st.expander("Show technical details"):
            st.exception(e)

    st.divider()

    # -----------------------------------------------------
    # Footer
    # -----------------------------------------------------

    st.caption(
        "🚀 NexusBI AI — Automated Exploratory Data Analysis"
    )