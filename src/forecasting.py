"""
=========================================================
Forecasting Module
NexusBI AI
Forecasting Controller
=========================================================
"""

import streamlit as st

from src.forecasting_components import show_forecasting


# =========================================================
# MAIN FORECASTING MODULE
# =========================================================

def run_forecasting(df):
    """
    Launch the NexusBI forecasting module.
    """

    try:

        show_forecasting(df)

    except Exception as e:

        st.error(
            f"❌ Forecasting module error: {str(e)}"
        )

        with st.expander("🔧 Technical Details"):

            st.exception(e)