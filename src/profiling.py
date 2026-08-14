"""
Data Profiling Module
AI Business Intelligence Assistant
"""

import pandas as pd

from src.utils import (
    calculate_data_quality,
    get_memory_usage,
    get_numeric_columns,
    get_categorical_columns,
    detect_date_columns,
)


def generate_profile(df: pd.DataFrame) -> dict:
    """
    Generate a comprehensive profile of the dataset.
    """

    profile = {
        "rows": len(df),
        "columns": len(df.columns),
        "duplicates": int(df.duplicated().sum()),
        "memory_usage": get_memory_usage(df),
        "quality_score": calculate_data_quality(df),
        "numeric": get_numeric_columns(df),
        "categorical": get_categorical_columns(df),
        "dates": detect_date_columns(df),
        "missing": df.isnull().sum(),
    }

    return profile


def get_column_information(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate detailed column information.
    """

    info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str),
        "Missing Values": df.isnull().sum().values,
        "Missing %": (
            df.isnull().sum().values / len(df) * 100
        ).round(2),
        "Unique Values": df.nunique().values,
    })

    return info


def get_missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return only columns with missing values.
    """

    missing = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values
    })

    missing = missing[
        missing["Missing Values"] > 0
    ]

    if len(df) > 0:
        missing["Percentage"] = (
            missing["Missing Values"] / len(df) * 100
        ).round(2)
    else:
        missing["Percentage"] = 0

    return missing.sort_values(
        by="Missing Values",
        ascending=False
    )


def get_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Count each data type.
    """

    dtype_df = (
        df.dtypes
        .astype(str)
        .value_counts()
        .reset_index()
    )

    dtype_df.columns = [
        "Data Type",
        "Count"
    ]

    return dtype_df


def get_duplicate_summary(df: pd.DataFrame) -> dict:
    """
    Duplicate row statistics.
    """

    duplicates = int(df.duplicated().sum())

    return {
        "duplicate_rows": duplicates,
        "duplicate_percentage": round(
            duplicates / len(df) * 100,
            2
        ) if len(df) else 0
    }