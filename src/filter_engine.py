"""
Filter Engine
NexusBI AI
"""

import pandas as pd
import streamlit as st


class FilterEngine:

    def __init__(self, df: pd.DataFrame):

        self.original_df = df.copy()
        self.df = df.copy()

    # ==========================================================
    # Detect Date Columns
    # ==========================================================

    def date_columns(self):

        cols = []

        for col in self.df.columns:

            try:

                pd.to_datetime(self.df[col])

                cols.append(col)

            except:

                pass

        return cols

    # ==========================================================
    # Detect Categorical Columns
    # ==========================================================

    def categorical_columns(self):

        return self.df.select_dtypes(

            include=["object", "category"]

        ).columns.tolist()

    # ==========================================================
    # Sidebar Filters
    # ==========================================================

    def show_filters(self):

        st.sidebar.header("🎯 Dashboard Filters")

        filtered = self.original_df.copy()

        # -------------------------
        # Date Filter
        # -------------------------

        dates = self.date_columns()

        if len(dates):

            date_col = st.sidebar.selectbox(

                "Date Column",

                ["None"] + dates

            )

            if date_col != "None":

                filtered[date_col] = pd.to_datetime(

                    filtered[date_col]

                )

                min_date = filtered[date_col].min()

                max_date = filtered[date_col].max()

                start, end = st.sidebar.date_input(

                    "Select Date Range",

                    value=(min_date, max_date)

                )

                if len((start, end)) == 2:

                    filtered = filtered[

                        (filtered[date_col] >= pd.Timestamp(start))

                        &

                        (filtered[date_col] <= pd.Timestamp(end))

                    ]

        # -------------------------
        # Category Filters
        # -------------------------

        for col in self.categorical_columns():

            if filtered[col].nunique() <= 50:

                options = sorted(

                    filtered[col]

                    .dropna()

                    .unique()

                )

                selected = st.sidebar.multiselect(

                    col,

                    options,

                    default=options

                )

                if len(selected):

                    filtered = filtered[

                        filtered[col].isin(selected)

                    ]

        self.df = filtered

        return self.df

    # ==========================================================
    # Reset
    # ==========================================================

    def reset(self):

        self.df = self.original_df.copy()

        return self.df