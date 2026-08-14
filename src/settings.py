"""
=========================================================
Settings Module
NexusBI AI Business Intelligence Assistant
=========================================================
"""

from pathlib import Path

import streamlit as st

from src.currency import (
    CURRENCY_OPTIONS,
    currency_code_from_label,
    currency_label_from_code,
    show_exchange_rate_info,
)


# =========================================================
# LOGO PATH
# =========================================================

def get_logo_path():
    """
    Return the correct NexusBI logo as a pathlib.Path.

    Light theme -> nexusbi_logo_light.png
    Dark theme  -> nexusbi_logo_dark.png

    A generic nexusbi_logo.png is used as a fallback.
    Returns None if no logo file exists.
    """

    assets_dir = (
        Path(__file__).resolve().parent.parent
        / "assets"
        / "images"
    )

    theme = str(
        st.session_state.get("theme", "Light")
    ).strip().lower()

    if theme == "dark":
        candidates = [
            assets_dir / "nexusbi_logo_dark.png",
            assets_dir / "nexusbi_logo.png",
            assets_dir / "nexusbi_logo_light.png",
        ]
    else:
        candidates = [
            assets_dir / "nexusbi_logo_light.png",
            assets_dir / "nexusbi_logo.png",
            assets_dir / "nexusbi_logo_dark.png",
        ]

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    return None


# =========================================================
# DEFAULT SETTINGS
# =========================================================

DEFAULT_SETTINGS = {
    "theme": "Light",
    "source_currency": "USD ($)",
    "currency": "USD ($)",  # display currency; kept for compatibility
    "decimal_precision": 2,
    "chart_style": "Interactive",
    "ai_response_style": "Detailed",
    "auto_clean": False,
}


# =========================================================
# INITIALIZE SETTINGS
# =========================================================

def initialize_settings():

    for key, value in DEFAULT_SETTINGS.items():

        if key not in st.session_state:

            st.session_state[key] = value


# =========================================================
# THEME CSS
# =========================================================

def apply_theme():

    initialize_settings()

    theme = st.session_state.get(
        "theme",
        "Light"
    )

    if theme == "Light":

        st.markdown(
            """
            <style>

            .stApp {
                background-color: #F8FAFC;
                color: #1E293B;
            }

            .main {
                background-color: #F8FAFC;
            }

            section[data-testid="stSidebar"] {
                background-color: #FFFFFF;
                border-right: 1px solid #E2E8F0;
            }

            section[data-testid="stSidebar"] * {
                color: #1E293B !important;
            }

            h1, h2, h3, h4, h5, h6 {
                color: #0F172A !important;
            }

            p, span, label {
                color: #1E293B;
            }

            [data-testid="stMetric"] {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                padding: 15px;
                border-radius: 14px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.05);
            }

            .stButton > button {
                background-color: #2563EB;
                color: white !important;
                border-radius: 10px;
                border: none;
            }

            .stButton > button:hover {
                background-color: #1D4ED8;
                color: white !important;
            }

            div[data-baseweb="select"] > div {
                background-color: #FFFFFF;
                color: #1E293B;
                border-color: #CBD5E1;
            }

            input, textarea {
                background-color: #FFFFFF !important;
                color: #1E293B !important;
            }

            [data-testid="stDataFrame"] {
                background-color: #FFFFFF;
            }

            [data-testid="stAlert"] {
                border-radius: 12px;
            }

            </style>
            """,
            unsafe_allow_html=True,
        )

    else:

        st.markdown(
            """
            <style>

            .stApp {
                background-color: #0F172A;
                color: #E2E8F0;
            }

            .main {
                background-color: #0F172A;
            }

            section[data-testid="stSidebar"] {
                background-color: #020617;
                border-right: 1px solid #1E293B;
            }

            section[data-testid="stSidebar"] * {
                color: #E2E8F0 !important;
            }

            h1, h2, h3, h4, h5, h6 {
                color: #F8FAFC !important;
            }

            p, span, label {
                color: #CBD5E1 !important;
            }

            [data-testid="stMetric"] {
                background-color: #1E293B;
                border: 1px solid #334155;
                padding: 15px;
                border-radius: 14px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.25);
            }

            [data-testid="stMetricLabel"] {
                color: #94A3B8 !important;
            }

            [data-testid="stMetricValue"] {
                color: #F8FAFC !important;
            }

            .stButton > button {
                background-color: #2563EB;
                color: white !important;
                border-radius: 10px;
                border: none;
            }

            .stButton > button:hover {
                background-color: #3B82F6;
                color: white !important;
            }

            div[data-baseweb="select"] > div {
                background-color: #1E293B;
                color: #F8FAFC;
                border-color: #475569;
            }

            div[data-baseweb="select"] span {
                color: #F8FAFC !important;
            }

            input, textarea {
                background-color: #1E293B !important;
                color: #F8FAFC !important;
                border-color: #475569 !important;
            }

            input::placeholder, textarea::placeholder {
                color: #94A3B8 !important;
            }

            [data-testid="stDataFrame"] {
                background-color: #1E293B;
            }

            [data-testid="stExpander"] {
                background-color: #1E293B;
                border-color: #334155;
            }

            [data-testid="stAlert"] {
                border-radius: 12px;
            }

            hr {
                border-color: #334155;
            }

            </style>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# RESET SETTINGS
# =========================================================

def reset_settings():

    for key, value in DEFAULT_SETTINGS.items():

        st.session_state[key] = value


# =========================================================
# CLEAR DATASET
# =========================================================

def clear_dataset():

    st.session_state.df = None
    st.session_state.file = None


# =========================================================
# SETTINGS PAGE
# =========================================================

def show_settings():

    initialize_settings()

    st.title("⚙️ Settings")

    st.markdown(
        "Customize your NexusBI AI experience. "
        "Changes are applied to the current session."
    )

    # =====================================================
    # APPEARANCE
    # =====================================================

    st.subheader("🎨 Appearance")

    col1, col2 = st.columns(2)

    with col1:

        theme_options = [
            "Light",
            "Dark",
        ]

        current_theme = st.session_state.get(
            "theme",
            "Light"
        )

        if current_theme not in theme_options:
            current_theme = "Light"
            st.session_state.theme = current_theme

        theme = st.selectbox(
            "Theme",
            theme_options,
            index=theme_options.index(
                current_theme
            ),
            key="theme_selector",
        )

        if theme != st.session_state.theme:

            st.session_state.theme = theme

            st.rerun()

    with col2:

        chart_options = [
            "Interactive",
            "Minimal",
            "Detailed",
        ]

        chart_style = st.selectbox(
            "Chart Style",
            chart_options,
            index=chart_options.index(
                st.session_state.chart_style
            ),
            key="settings_chart_style",
        )

        st.session_state.chart_style = chart_style

    # =====================================================
    # NUMBER & CURRENCY
    # =====================================================

    st.divider()

    st.subheader("💱 Number & Currency")

    col1, col2 = st.columns(2)

    with col1:

        currency_labels = list(CURRENCY_OPTIONS.keys())

        current_source = st.session_state.get(
            "source_currency",
            "USD ($)"
        )

        if current_source not in currency_labels:
            current_source = "USD ($)"
            st.session_state.source_currency = current_source

        source_currency = st.selectbox(
            "Dataset / Source Currency",
            currency_labels,
            index=currency_labels.index(
                current_source
            ),
            key="settings_source_currency",
            help=(
                "Currency in which the monetary values in the "
                "uploaded dataset are assumed to be stored."
            ),
        )

        st.session_state.source_currency = source_currency

    with col2:

        current_display = st.session_state.get(
            "currency",
            "USD ($)"
        )

        if current_display not in currency_labels:
            current_display = "USD ($)"
            st.session_state.currency = current_display

        display_currency = st.selectbox(
            "Display Currency",
            currency_labels,
            index=currency_labels.index(
                current_display
            ),
            key="settings_display_currency",
            help=(
                "Currency NexusBI should use when displaying "
                "monetary values."
            ),
        )

        st.session_state.currency = display_currency

    source_code = currency_code_from_label(
        st.session_state.source_currency
    )

    display_code = currency_code_from_label(
        st.session_state.currency
    )

    if source_code == display_code:

        st.success(
            f"💱 Currency conversion disabled — "
            f"both currencies are {source_code}."
        )

    else:

        show_exchange_rate_info(
            source_code,
            display_code,
        )

    precision = st.selectbox(
        "Decimal Precision",
        [0, 1, 2, 3, 4],
        index=[
            0, 1, 2, 3, 4
        ].index(
            st.session_state.decimal_precision
        ),
        key="settings_precision",
    )

    st.session_state.decimal_precision = precision

    # =====================================================
    # AI SETTINGS
    # =====================================================

    st.divider()

    st.subheader("🤖 AI Assistant")

    ai_styles = [
        "Concise",
        "Balanced",
        "Detailed",
    ]

    ai_style = st.selectbox(
        "AI Response Style",
        ai_styles,
        index=ai_styles.index(
            st.session_state.ai_response_style
        ),
        key="settings_ai_style",
    )

    st.session_state.ai_response_style = ai_style

    auto_clean = st.toggle(
        "🧹 Enable automatic dataset cleaning",
        value=st.session_state.auto_clean,
        key="settings_auto_clean",
    )

    st.session_state.auto_clean = auto_clean

    # =====================================================
    # CURRENT SETTINGS
    # =====================================================

    st.divider()

    st.subheader("📋 Current Settings")

    settings_data = {
        "Theme": st.session_state.theme,
        "Source Currency": st.session_state.source_currency,
        "Display Currency": st.session_state.currency,
        "Decimal Precision": st.session_state.decimal_precision,
        "Chart Style": st.session_state.chart_style,
        "AI Response Style": st.session_state.ai_response_style,
        "Automatic Cleaning": (
            "Enabled"
            if st.session_state.auto_clean
            else "Disabled"
        ),
    }

    for setting, value in settings_data.items():

        col1, col2 = st.columns([2, 3])

        with col1:
            st.write(f"**{setting}**")

        with col2:
            st.write(str(value))

    # =====================================================
    # DATA MANAGEMENT
    # =====================================================

    st.divider()

    st.subheader("🗃️ Data Management")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🗑 Clear Uploaded Dataset",
            use_container_width=True,
        ):

            clear_dataset()

            st.success(
                "✅ Uploaded dataset cleared."
            )

            st.rerun()

    with col2:

        if st.button(
            "🔄 Reset Settings",
            use_container_width=True,
        ):

            reset_settings()

            st.success(
                "✅ Settings restored to defaults."
            )

            st.rerun()

    # =====================================================
    # APPLICATION RESET
    # =====================================================

    st.divider()

    st.subheader("⚠️ Application Reset")

    st.warning(
        "This will clear the uploaded dataset, "
        "AI conversation, suggestions and settings."
    )

    if st.button(
        "🔴 Reset NexusBI",
        type="primary",
        use_container_width=True,
    ):

        st.session_state.df = None
        st.session_state.file = None

        st.session_state.messages = []
        st.session_state.ai_suggestions = []
        st.session_state.suggestions_generated = False

        if "report_data" in st.session_state:
            del st.session_state.report_data

        reset_settings()

        st.success(
            "✅ NexusBI has been reset successfully."
        )

        st.rerun()

    st.divider()

    st.caption(
        "🚀 NexusBI AI — Business Intelligence Platform"
    )