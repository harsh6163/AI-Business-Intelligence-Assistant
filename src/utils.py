"""
Utility functions for AI Business Intelligence Assistant
"""

import pandas as pd


def format_size(size_bytes: int) -> str:
    """
    Convert bytes into a human-readable format.
    """

    if size_bytes < 1024:
        return f"{size_bytes} Bytes"

    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.2f} KB"

    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):.2f} MB"

    else:
        return f"{size_bytes / (1024 ** 3):.2f} GB"


def calculate_data_quality(df: pd.DataFrame) -> float:
    """
    Calculate a simple data quality score.
    """

    total_cells = df.shape[0] * df.shape[1]

    if total_cells == 0:
        return 0

    missing_cells = df.isnull().sum().sum()

    duplicate_rows = df.duplicated().sum()

    missing_score = (
        (total_cells - missing_cells) / total_cells
    ) * 100

    duplicate_penalty = duplicate_rows * 0.1

    score = missing_score - duplicate_penalty

    return round(max(score, 0), 2)


def get_memory_usage(df: pd.DataFrame) -> int:
    """
    Return dataframe memory usage in bytes.
    """
    return int(df.memory_usage(deep=True).sum())


def detect_date_columns(df: pd.DataFrame):
    """
    Detect possible date columns.
    """

    date_columns = []

    for col in df.columns:

        if "date" in col.lower():
            date_columns.append(col)

    return date_columns


def get_numeric_columns(df):
    return list(df.select_dtypes(include="number").columns)


def get_categorical_columns(df):
    return list(df.select_dtypes(include=["object", "category"]).columns)