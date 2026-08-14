"""
Cleaning Components
NexusBI AI
"""

import streamlit as st
from src.dashboard_components import (
    section_header,
    metric_row,
    ai_insight
)


# ==========================================================
# DATASET SUMMARY
# ==========================================================

def show_summary(report):

    section_header("📊 Dataset Summary")

    kpis = {
        "Rows": report["Rows"],
        "Columns": report["Columns"],
        "Missing": report["Missing"],
        "Duplicates": report["Duplicates"]
    }

    metric_row(kpis)

    c1, c2 = st.columns(2)

    with c1:

        st.metric(
            "Memory Usage",
            report["Memory"]
        )

    with c2:

        st.metric(
            "Quality Score",
            f"{report['Quality Score']}%"
        )


# ==========================================================
# COLUMN INFORMATION
# ==========================================================

def show_column_information(info_df):

    section_header("📑 Column Information")

    st.dataframe(
        info_df,
        use_container_width=True
    )


# ==========================================================
# MISSING VALUES
# ==========================================================

def show_missing_report(report):

    section_header("⚠ Missing Values")

    st.dataframe(
        report,
        use_container_width=True
    )


# ==========================================================
# DATA PREVIEW
# ==========================================================

def show_preview(df):

    section_header("👀 Dataset Preview")

    st.dataframe(
        df,
        use_container_width=True,
        height=350
    )


# ==========================================================
# CLEANING STATUS
# ==========================================================

def cleaning_status(clean):

    if clean:

        st.success(
            "✅ Dataset is clean."
        )

    else:

        st.warning(
            "⚠ Dataset requires cleaning."
        )


# ==========================================================
# AI INSIGHTS
# ==========================================================

def cleaning_insights(report):

    section_header("🤖 AI Cleaning Insights")

    if report["Missing"] == 0:

        ai_insight(
            "No missing values detected."
        )

    else:

        ai_insight(
            f"Dataset contains {report['Missing']} missing values."
        )

    if report["Duplicates"] == 0:

        ai_insight(
            "No duplicate rows found."
        )

    else:

        ai_insight(
            f"{report['Duplicates']} duplicate rows detected."
        )

    ai_insight(
        f"Dataset quality score: {report['Quality Score']}%"
    )


# ==========================================================
# DOWNLOAD BUTTONS
# ==========================================================

def download_buttons(engine):

    section_header("📥 Download Cleaned Dataset")

    c1, c2 = st.columns(2)

    with c1:

        st.download_button(

            label="⬇ Download CSV",

            data=engine.to_csv(),

            file_name="cleaned_dataset.csv",

            mime="text/csv",

            use_container_width=True

        )

    with c2:

        st.download_button(

            label="⬇ Download Excel",

            data=engine.to_excel(),

            file_name="cleaned_dataset.xlsx",

            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

            use_container_width=True

        )


# ==========================================================
# OPERATION SUCCESS
# ==========================================================

def operation_message(message):

    st.success(message)


# ==========================================================
# OPERATION ERROR
# ==========================================================

def error_message(message):

    st.error(message)