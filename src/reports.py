"""
=========================================================
Reports Module
NexusBI AI Business Intelligence Assistant
=========================================================
"""

import streamlit as st

from src.reports_components import show_reports


def reports_page(df):
    """
    Main Reports page controller.
    """

    if df is None:

        st.title("📄 Business Reports")

        st.warning(
            "⚠️ Please upload a dataset first."
        )

        return

    show_reports(df)