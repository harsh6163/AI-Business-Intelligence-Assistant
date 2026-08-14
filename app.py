import streamlit as st

from src.data_loader import load_data
from src.dashboard import show_dashboard
from src.ai_chat import show_ai_chat
from src.eda import show_eda
from src.forecasting import run_forecasting
from src.reports import reports_page
from src.settings import (
    show_settings,
    apply_theme,
    initialize_settings,
    get_logo_path,
)

from src.cleaning import (
    profile_dataset,
    get_missing_summary,
    fill_missing_values,
    dataset_health_score,
    smart_recommendations,
    auto_clean_dataset,
    dataframe_to_csv
)

from src.cleaning_utils import dataset_memory
from src.dataframe_utils import safe_dataframe

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="AI Business Intelligence Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# INITIALIZE SETTINGS + APPLY NEXUSBI THEME
# =====================================================

initialize_settings()
apply_theme()

# =====================================================
# NEXUSBI BRAND HEADER
# =====================================================

logo_path = get_logo_path()

header_col1, header_col2 = st.columns([1, 5])

with header_col1:

    if logo_path is not None and logo_path.exists():

        st.image(
            str(logo_path),
            width=180
        )

    else:

        st.markdown(
            "<h2>NexusBI</h2>",
            unsafe_allow_html=True
        )

with header_col2:

    st.markdown(
        """<div style="padding-top:8px;">
<h1 style="margin:0;font-size:32px;font-weight:700;">NexusBI</h1>
<p style="margin-top:6px;font-size:16px;color:#64748B;">AI-powered business intelligence for smarter decisions.</p>
</div>""",
        unsafe_allow_html=True
    )

st.divider()

# =====================================================
# SESSION STATE
# =====================================================

if "df" not in st.session_state:
    st.session_state.df = None

if "file" not in st.session_state:
    st.session_state.file = None

# =====================================================
# SIDEBAR
# =====================================================

if logo_path is not None and logo_path.exists():
    st.sidebar.image(
        str(logo_path),
        use_container_width=True
    )
else:
    st.sidebar.markdown("## NexusBI")

st.sidebar.caption(
    "AI Business Intelligence Assistant"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "📂 Upload Dataset",
        "📊 Dashboard",
        "🧹 Data Cleaning",
        "📈 EDA",
        "🤖 AI Assistant",
        "📉 Forecasting",
        "📄 Reports",
        "⚙️ Settings"
    ]
)

# =====================================================
# HOME
# =====================================================

if page == "🏠 Home":

    # =================================================
    # HERO
    # =================================================

    st.markdown(
        """
        <div style="
            padding: 8px 0 18px 0;
        ">
            <h1 style="
                margin: 0;
                font-size: 38px;
                font-weight: 750;
            ">
                Welcome 👋
            </h1>
            <p style="
                margin: 8px 0 0 0;
                font-size: 18px;
                color: #64748B;
            ">
                Explore your data, discover insights, and make smarter business decisions.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # =================================================
    # DATASET STATUS
    # =================================================

    if st.session_state.df is None:

        st.info(
            "📂 No dataset loaded yet. Use **Upload Dataset** from the sidebar to get started."
        )

        status_cols = st.columns(4)

        with status_cols[0]:
            st.metric("Dataset", "Not loaded")

        with status_cols[1]:
            st.metric("Dashboard", "Ready")

        with status_cols[2]:
            st.metric("AI Assistant", "Ready")

        with status_cols[3]:
            st.metric("Reports", "Ready")

    else:

        df_home = st.session_state.df

        status_cols = st.columns(4)

        with status_cols[0]:
            st.metric("Rows", f"{len(df_home):,}")

        with status_cols[1]:
            st.metric("Columns", f"{len(df_home.columns):,}")

        with status_cols[2]:
            st.metric(
                "Missing Values",
                f"{int(df_home.isna().sum().sum()):,}"
            )

        with status_cols[3]:
            st.metric(
                "Duplicate Rows",
                f"{int(df_home.duplicated().sum()):,}"
            )

        st.success(
            "✅ Dataset loaded. Your NexusBI workspace is ready."
        )

    st.divider()

    # =================================================
    # FEATURES
    # =================================================

    st.subheader("🚀 NexusBI Workspace")

    feature_cols = st.columns(2)

    features = [
        (
            "📂 Upload Dataset",
            "Import CSV or Excel data and preview it safely."
        ),
        (
            "📊 Dashboard",
            "Explore KPIs, charts, filters, trends, and business performance."
        ),
        (
            "🧹 Data Cleaning",
            "Identify missing values, duplicates, and improve dataset quality."
        ),
        (
            "📈 EDA",
            "Automatically explore distributions, relationships, correlations, and insights."
        ),
        (
            "🤖 AI Assistant",
            "Ask natural-language questions about your uploaded business data."
        ),
        (
            "📉 Forecasting",
            "Analyze time-based data and generate forecasts when suitable date and numeric columns are available."
        ),
        (
            "📄 Reports",
            "Generate business-ready reports from your dataset and analysis."
        ),
        (
            "⚙️ Settings",
            "Control appearance, currency, precision, and AI preferences."
        ),
    ]

    for index, (title, description) in enumerate(features):

        with feature_cols[index % 2]:

            st.markdown(
                f"""
                <div style="
                    border: 1px solid rgba(128,128,128,0.22);
                    border-radius: 14px;
                    padding: 18px;
                    margin-bottom: 14px;
                    min-height: 105px;
                ">
                    <div style="
                        font-size: 18px;
                        font-weight: 700;
                        margin-bottom: 6px;
                    ">
                        {title}
                    </div>
                    <div style="
                        color: #64748B;
                        line-height: 1.5;
                    ">
                        {description}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    st.caption(
        "NexusBI • AI-powered business intelligence for smarter decisions."
    )

# =====================================================
# UPLOAD DATASET
# =====================================================

elif page == "📂 Upload Dataset":

    st.title("📂 Upload Dataset")

    uploaded_file = st.file_uploader(
        "Choose CSV or Excel File",
        type=["csv", "xlsx"]
    )

    if uploaded_file is not None:

        try:

            df = load_data(uploaded_file)

            st.session_state.df = df
            st.session_state.file = uploaded_file

            st.success("✅ Dataset uploaded successfully!")

            st.subheader("Dataset Preview")

            safe_dataframe(
                df.head(),
                use_container_width=True,
                hide_index=True
            )

        except Exception as e:

            st.error(f"❌ {e}")

# =====================================================
# DASHBOARD
# =====================================================

elif page == "📊 Dashboard":

    st.title("📊 Dashboard")

    if st.session_state.df is None:

        st.warning("⚠ Please upload a dataset first.")

    else:

        show_dashboard(
            st.session_state.df,
            st.session_state.file
        )

# =====================================================
# DATA CLEANING
# =====================================================

elif page == "🧹 Data Cleaning":

    st.title("🧹 Data Cleaning")

    if st.session_state.df is None:

        st.warning("⚠ Please upload a dataset first.")

    else:

        df = st.session_state.df

        # =================================================
        # DATASET OVERVIEW
        # =================================================

        st.subheader("📊 Dataset Overview")

        profile = profile_dataset(df)

        health = dataset_health_score(df)

        memory = dataset_memory(df)

        # Health score

        st.metric(
            "Dataset Health",
            f"{health}%"
        )

        # Main KPIs

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Rows",
                f"{profile['rows']:,}"
            )

        with col2:

            st.metric(
                "Columns",
                profile["columns"]
            )

        with col3:

            st.metric(
                "Missing Values",
                f"{profile['missing_values']:,}"
            )

        with col4:

            st.metric(
                "Duplicate Rows",
                f"{profile['duplicate_rows']:,}"
            )

        # Secondary information

        c1, c2 = st.columns(2)

        with c1:

            st.metric(
                "Memory Usage",
                memory
            )

        with c2:

            st.metric(
                "Numeric Columns",
                len(profile["numeric_columns"])
            )

        # =================================================
        # AI CLEANING RECOMMENDATIONS
        # =================================================

        st.divider()

        st.subheader("🤖 Cleaning Recommendations")

        recommendations = smart_recommendations(df)

        for recommendation in recommendations:

            st.info(
                recommendation
            )

        # =================================================
        # MISSING VALUE HANDLING
        # =================================================

        st.divider()

        st.subheader("⚠ Missing Value Handling")

        missing_summary = get_missing_summary(df)

        missing_summary = missing_summary[
            missing_summary["Missing Values"] > 0
        ]

        if missing_summary.empty:

            st.success(
                "✅ No missing values found in the dataset."
            )

        else:

            st.write(
                "Select a cleaning strategy for each column:"
            )

            strategy_dict = {}

            for _, row in missing_summary.iterrows():

                column = row["Column"]

                missing_count = int(
                    row["Missing Values"]
                )

                col1, col2, col3 = st.columns(
                    [3, 1, 2]
                )

                with col1:

                    st.write(
                        f"**{column}**"
                    )

                with col2:

                    st.write(
                        f"{missing_count:,}"
                    )

                with col3:

                    strategy = st.selectbox(

                        "Strategy",

                        [
                            "Mean",
                            "Median",
                            "Mode",
                            "Zero",
                            "Unknown",
                            "Drop",
                            "Keep"
                        ],

                        key=f"missing_strategy_{column}"

                    )

                strategy_dict[column] = strategy

            st.write("")

            if st.button(
                "🧹 Apply Missing Value Cleaning",
                use_container_width=True
            ):

                try:

                    cleaned_df = fill_missing_values(
                        st.session_state.df,
                        strategy_dict
                    )

                    st.session_state.df = cleaned_df

                    st.success(
                        "✅ Missing values cleaned successfully."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"❌ Cleaning failed: {e}"
                    )

        # =================================================
        # DUPLICATE ROW REMOVAL
        # =================================================

        st.divider()

        st.subheader("🗑 Duplicate Rows")

        duplicate_count = int(
            df.duplicated().sum()
        )

        if duplicate_count == 0:

            st.success(
                "✅ No duplicate rows found."
            )

        else:

            st.warning(
                f"⚠ {duplicate_count:,} duplicate rows detected."
            )

            if st.button(
                "🗑 Remove Duplicate Rows",
                use_container_width=True
            ):

                try:

                    cleaned_df = df.drop_duplicates()

                    removed = (
                        len(df)
                        - len(cleaned_df)
                    )

                    st.session_state.df = cleaned_df

                    st.success(
                        f"✅ Removed {removed:,} duplicate rows."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"❌ Could not remove duplicates: {e}"
                    )

        # =================================================
        # AUTO CLEANING
        # =================================================

        st.divider()

        st.subheader("✨ Automatic Cleaning")

        st.write(
            "Automatically apply recommended cleaning operations "
            "to the dataset."
        )

        if st.button(
            "✨ Auto Clean Dataset",
            use_container_width=True
        ):

            try:

                cleaned_df = auto_clean_dataset(
                    st.session_state.df
                )

                st.session_state.df = cleaned_df

                st.success(
                    "✅ Automatic cleaning completed successfully."
                )

                st.rerun()

            except Exception as e:

                st.error(
                    f"❌ Automatic cleaning failed: {e}"
                )

        # =================================================
        # CURRENT DATASET PREVIEW
        # =================================================

        st.divider()

        st.subheader("👀 Cleaned Dataset Preview")

        preview_df = st.session_state.df.head(20).copy()

        # Convert categorical columns to normal values
        for col in preview_df.columns:

            if str(preview_df[col].dtype) == "category":

                preview_df[col] = preview_df[col].astype(object)

        safe_dataframe(
            preview_df,
            use_container_width=True,
            hide_index=True
        )

        # =================================================
        # DOWNLOAD
        # =================================================

        st.divider()

        st.subheader("📥 Download Cleaned Dataset")

        csv_data = dataframe_to_csv(
            st.session_state.df
        )

        st.download_button(

            label="⬇ Download Cleaned CSV",

            data=csv_data,

            file_name="cleaned_dataset.csv",

            mime="text/csv",

            use_container_width=True

        )


# =====================================================
# EDA
# =====================================================

elif page == "📈 EDA":

    if st.session_state.df is None:

        st.title("📈 Exploratory Data Analysis")

        st.warning(
            "⚠️ Please upload a dataset first."
        )

    else:

        show_eda(
            st.session_state.df
        )


# =====================================================
# AI ASSISTANT
# =====================================================

elif page == "🤖 AI Assistant":

    if st.session_state.df is None:

        st.warning("⚠ Please upload a dataset first.")

    else:

        show_ai_chat()

# =====================================================
# FORECASTING
# =====================================================

elif page == "📉 Forecasting":

    if st.session_state.df is None:

        st.title("📉 Forecasting")

        st.warning(
            "⚠️ Please upload a dataset first."
        )

    else:

        run_forecasting(
            st.session_state.df
        )

# =====================================================
# REPORTS
# =====================================================

elif page == "📄 Reports":

    reports_page(
        st.session_state.df
    )

# =====================================================
# SETTINGS
# =====================================================

elif page == "⚙️ Settings":

    show_settings()