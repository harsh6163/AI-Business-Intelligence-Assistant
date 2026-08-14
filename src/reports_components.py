"""
=========================================================
Reports Components
NexusBI AI Business Intelligence Assistant
=========================================================
"""

import io
import pandas as pd
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)

from src.reports_engine import build_report_data


# =========================================================
# FORMAT NUMBER
# =========================================================

def format_number(value):

    if value is None:
        return "N/A"

    try:

        value = float(value)

        if abs(value) >= 1_000_000_000:
            return f"{value / 1_000_000_000:.2f}B"

        if abs(value) >= 1_000_000:
            return f"{value / 1_000_000:.2f}M"

        if abs(value) >= 1_000:
            return f"{value / 1_000:.2f}K"

        return f"{value:,.2f}"

    except Exception:

        return str(value)


# =========================================================
# REPORT HEADER
# =========================================================

def show_report_header():

    st.title("📄 Business Reports")

    st.markdown(
        """
        Generate an automatic business intelligence report
        from your uploaded dataset.
        """
    )


# =========================================================
# OVERVIEW CARDS
# =========================================================

def show_overview_cards(report_data):

    overview = report_data["overview"]

    quality = report_data["quality"]

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Rows",
            f"{overview['rows']:,}"
        )

    with col2:

        st.metric(
            "Columns",
            f"{overview['columns']:,}"
        )

    with col3:

        st.metric(
            "Missing Values",
            f"{overview['missing_values']:,}"
        )

    with col4:

        st.metric(
            "Data Health",
            f"{quality['health_score']:.1f}%"
        )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Numeric Columns",
            overview["numeric_columns"]
        )

    with col2:

        st.metric(
            "Categorical Columns",
            overview["categorical_columns"]
        )

    with col3:

        st.metric(
            "Duplicate Rows",
            f"{overview['duplicate_rows']:,}"
        )

    with col4:

        st.metric(
            "Memory",
            f"{overview['memory_mb']:.2f} MB"
        )


# =========================================================
# DATA QUALITY
# =========================================================

def show_data_quality(report_data):

    quality = report_data["quality"]

    st.subheader("🔍 Data Quality")

    if quality["health_score"] >= 90:

        st.success(
            f"Excellent dataset health: "
            f"{quality['health_score']:.1f}%"
        )

    elif quality["health_score"] >= 70:

        st.warning(
            f"Moderate dataset health: "
            f"{quality['health_score']:.1f}%"
        )

    else:

        st.error(
            f"Dataset requires attention: "
            f"{quality['health_score']:.1f}%"
        )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Missing Values",
            quality["missing_values"]
        )

    with col2:

        st.metric(
            "Duplicate Rows",
            quality["duplicate_rows"]
        )


# =========================================================
# NUMERIC STATISTICS
# =========================================================

def show_numeric_statistics(report_data):

    st.subheader("📊 Numeric Statistics")

    statistics = report_data[
        "numeric_statistics"
    ]

    if statistics.empty:

        st.info(
            "No numeric columns were found."
        )

        return

    display_columns = [
        column
        for column in [
            "Column",
            "count",
            "mean",
            "std",
            "min",
            "25%",
            "50%",
            "75%",
            "max"
        ]
        if column in statistics.columns
    ]

    display_df = statistics[
        display_columns
    ].copy()

    for column in display_df.columns:

        if column != "Column":

            display_df[column] = pd.to_numeric(
                display_df[column],
                errors="coerce"
            ).round(2)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# BUSINESS INSIGHTS
# =========================================================

def show_business_insights(report_data):

    st.subheader("💡 Business Insights")

    insights = report_data[
        "business_insights"
    ]

    if not insights:

        st.info(
            "No automatic insights could be generated."
        )

        return

    for insight in insights:

        st.markdown(
            f"""
            <div style="
                background:#FFFFFF;
                color:#1E293B;
                border-left:5px solid #2563EB;
                padding:15px 18px;
                border-radius:12px;
                margin-bottom:10px;
                box-shadow:0 4px 12px rgba(0,0,0,.06);
                line-height:1.6;
            ">
                💡 {insight}
            </div>
            """,
            unsafe_allow_html=True
        )


# =========================================================
# CATEGORY ANALYSIS
# =========================================================

def show_category_analysis(report_data):

    st.subheader("🏆 Category Analysis")

    category_df = report_data[
        "category_analysis"
    ]

    if category_df.empty:

        st.info(
            "No suitable categorical columns were found."
        )

        return

    columns = category_df[
        "Column"
    ].unique()

    selected_column = st.selectbox(
        "Select category column",
        columns,
        key="report_category_column"
    )

    filtered = category_df[
        category_df["Column"] == selected_column
    ].copy()

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# PDF HELPERS
# =========================================================

def _pdf_table(data, col_widths=None):

    table = Table(
        data,
        colWidths=col_widths,
        repeatRows=1
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#2563EB")
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold"
                ),
                (
                    "FONTNAME",
                    (0, 1),
                    (-1, -1),
                    "Helvetica"
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.grey
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#F8FAFC")
                    ]
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                )
            ]
        )
    )

    return table


# =========================================================
# CREATE PDF
# =========================================================

def create_pdf_report(report_data):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=24,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1E3A8A"),
        spaceAfter=12
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "Heading",
        parent=styles["Heading2"],
        fontSize=15,
        leading=19,
        textColor=colors.HexColor("#1E40AF"),
        spaceBefore=12,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#334155"),
        spaceAfter=7
    )

    story = []

    # -----------------------------------------------------
    # Title
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "NexusBI AI",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Business Intelligence Report",
            subtitle_style
        )
    )

    # -----------------------------------------------------
    # Executive Overview
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "1. Executive Overview",
            heading_style
        )
    )

    overview = report_data["overview"]
    quality = report_data["quality"]

    overview_data = [
        ["Metric", "Value"],

        ["Rows", f"{overview['rows']:,}"],

        ["Columns", f"{overview['columns']:,}"],

        [
            "Numeric Columns",
            str(overview["numeric_columns"])
        ],

        [
            "Categorical Columns",
            str(overview["categorical_columns"])
        ],

        [
            "Missing Values",
            f"{overview['missing_values']:,}"
        ],

        [
            "Duplicate Rows",
            f"{overview['duplicate_rows']:,}"
        ],

        [
            "Data Health",
            f"{quality['health_score']:.1f}%"
        ]
    ]

    story.append(
        _pdf_table(
            overview_data,
            col_widths=[
                80 * mm,
                70 * mm
            ]
        )
    )

    story.append(
        Spacer(1, 10)
    )

    # -----------------------------------------------------
    # Data Quality
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "2. Data Quality",
            heading_style
        )
    )

    if quality["health_score"] >= 90:

        quality_text = (
            "The dataset demonstrates excellent "
            "overall data quality."
        )

    elif quality["health_score"] >= 70:

        quality_text = (
            "The dataset demonstrates moderate "
            "data quality and may benefit from "
            "additional cleaning."
        )

    else:

        quality_text = (
            "The dataset requires data-quality "
            "attention before advanced analysis."
        )

    story.append(
        Paragraph(
            quality_text,
            body_style
        )
    )

    # -----------------------------------------------------
    # Numeric Statistics
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "3. Numeric Analysis",
            heading_style
        )
    )

    statistics = report_data[
        "numeric_statistics"
    ]

    if not statistics.empty:

        pdf_data = [
            [
                "Column",
                "Mean",
                "Min",
                "Median",
                "Max"
            ]
        ]

        for _, row in statistics.iterrows():

            pdf_data.append(
                [
                    str(row["Column"]),
                    format_number(row["mean"]),
                    format_number(row["min"]),
                    format_number(row["50%"]),
                    format_number(row["max"])
                ]
            )

        story.append(
            _pdf_table(
                pdf_data,
                col_widths=[
                    60 * mm,
                    25 * mm,
                    25 * mm,
                    25 * mm,
                    25 * mm
                ]
            )
        )

    else:

        story.append(
            Paragraph(
                "No numeric columns were available.",
                body_style
            )
        )

    # -----------------------------------------------------
    # Business Insights
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "4. Business Insights",
            heading_style
        )

    )

    for insight in report_data[
        "business_insights"
    ]:

        story.append(
            Paragraph(
                f"• {insight}",
                body_style
            )
        )

    # -----------------------------------------------------
    # Category Analysis
    # -----------------------------------------------------

    story.append(
        PageBreak()
    )

    story.append(
        Paragraph(
            "5. Category Analysis",
            heading_style
        )
    )

    category_df = report_data[
        "category_analysis"
    ]

    if not category_df.empty:

        category_pdf = [
            [
                "Column",
                "Category",
                "Count"
            ]
        ]

        for _, row in category_df.head(50).iterrows():

            category_pdf.append(
                [
                    str(row["Column"]),
                    str(row["Category"]),
                    str(row["Count"])
                ]
            )

        story.append(
            _pdf_table(
                category_pdf,
                col_widths=[
                    55 * mm,
                    75 * mm,
                    25 * mm
                ]
            )
        )

    else:

        story.append(
            Paragraph(
                "No suitable categorical data "
                "was found.",
                body_style
            )
        )

    # -----------------------------------------------------
    # Recommendations
    # -----------------------------------------------------

    story.append(
        Paragraph(
            "6. Recommendations",
            heading_style
        )
    )

    recommendations = []

    if quality["missing_values"] > 0:

        recommendations.append(
            "Review and handle missing values "
            "before advanced analysis."
        )

    if quality["duplicate_rows"] > 0:

        recommendations.append(
            "Review duplicate records and remove "
            "unnecessary duplicates."
        )

    if overview["numeric_columns"] > 0:

        recommendations.append(
            "Monitor important numeric KPIs and "
            "their trends over time."
        )

    if overview["categorical_columns"] > 0:

        recommendations.append(
            "Compare important business categories "
            "to identify high-performing segments."
        )

    if not recommendations:

        recommendations.append(
            "The dataset appears suitable for "
            "further business intelligence analysis."
        )

    for recommendation in recommendations:

        story.append(
            Paragraph(
                f"• {recommendation}",
                body_style
            )
        )

    # -----------------------------------------------------
    # Footer
    # -----------------------------------------------------

    story.append(
        Spacer(1, 15)
    )

    story.append(
        Paragraph(
            "Generated by NexusBI AI Business Intelligence Assistant",
            subtitle_style
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# =========================================================
# MAIN REPORT PAGE
# =========================================================

def show_reports(df):

    show_report_header()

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
    # BUILD REPORT
    # =====================================================

    with st.spinner(
        "🧠 Analyzing dataset and preparing report..."
    ):

        try:

            report_data = build_report_data(df)

        except Exception as e:

            st.error(
                f"❌ Report generation failed: {str(e)}"
            )

            return

    # =====================================================
    # STORE REPORT
    # =====================================================

    st.session_state.report_data = report_data

    # =====================================================
    # OVERVIEW
    # =====================================================

    show_overview_cards(
        report_data
    )

    st.divider()

    # =====================================================
    # DATA QUALITY
    # =====================================================

    show_data_quality(
        report_data
    )

    st.divider()

    # =====================================================
    # BUSINESS INSIGHTS
    # =====================================================

    show_business_insights(
        report_data
    )

    st.divider()

    # =====================================================
    # NUMERIC ANALYSIS
    # =====================================================

    show_numeric_statistics(
        report_data
    )

    st.divider()

    # =====================================================
    # CATEGORY ANALYSIS
    # =====================================================

    show_category_analysis(
        report_data
    )

    st.divider()

    # =====================================================
    # EXPORT
    # =====================================================

    st.subheader("📥 Export Report")

    col1, col2 = st.columns(2)

    # -----------------------------------------------------
    # PDF
    # -----------------------------------------------------

    with col1:

        try:

            pdf_data = create_pdf_report(
                report_data
            )

            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_data,
                file_name="NexusBI_Business_Report.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="download_business_report"
            )

        except Exception as e:

            st.error(
                f"❌ PDF generation failed: {str(e)}"
            )

    # -----------------------------------------------------
    # CSV
    # -----------------------------------------------------

    with col2:

        statistics = report_data[
            "numeric_statistics"
        ]

        if not statistics.empty:

            csv_data = statistics.to_csv(
                index=False
            ).encode("utf-8")

        else:

            csv_data = (
                "No numeric statistics available."
            ).encode("utf-8")

        st.download_button(
            label="📊 Download Statistics CSV",
            data=csv_data,
            file_name="NexusBI_Report_Statistics.csv",
            mime="text/csv",
            use_container_width=True,
            key="download_report_statistics"
        )