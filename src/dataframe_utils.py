"""
NexusBI DataFrame Display Utilities
Phase 1 reliability helpers.
"""

import pandas as pd
import streamlit as st


def make_streamlit_safe(df: pd.DataFrame) -> pd.DataFrame:
    """Return a display-only copy that is safe for Streamlit/PyArrow."""
    if df is None:
        return df

    safe_df = df.copy()

    # Duplicate column names can also confuse Arrow.
    if safe_df.columns.duplicated().any():
        seen = {}
        new_columns = []
        for column in safe_df.columns:
            name = str(column)
            count = seen.get(name, 0)
            new_columns.append(name if count == 0 else f"{name}_{count}")
            seen[name] = count + 1
        safe_df.columns = new_columns

    for column in safe_df.columns:
        dtype = safe_df[column].dtype

        if (
            isinstance(dtype, pd.CategoricalDtype)
            or pd.api.types.is_object_dtype(dtype)
            or pd.api.types.is_string_dtype(dtype)
        ):
            safe_df[column] = safe_df[column].astype("string")

    return safe_df


def safe_dataframe(df: pd.DataFrame, **kwargs):
    """Display a dataframe safely; fall back to all-string display if Arrow fails."""
    if df is None:
        st.info("No data available.")
        return

    safe_df = make_streamlit_safe(df)

    try:
        st.dataframe(safe_df, **kwargs)
    except Exception:
        fallback = safe_df.astype("string")
        st.dataframe(fallback, **kwargs)