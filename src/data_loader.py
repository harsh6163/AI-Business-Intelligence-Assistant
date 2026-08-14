"""
Data Loader Module
AI Business Intelligence Assistant
"""

import pandas as pd


SUPPORTED_EXTENSIONS = (".csv", ".xlsx", ".xls")


def load_data(uploaded_file):
    """
    Load CSV or Excel file into a Pandas DataFrame.
    """

    if uploaded_file is None:
        raise ValueError("No file uploaded.")

    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        return _load_csv(uploaded_file)

    elif filename.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)

    else:
        raise ValueError(
            "Unsupported file format. Please upload a CSV or Excel file."
        )


def _load_csv(uploaded_file):
    """
    Load CSV using multiple encodings.
    """

    encodings = [
        "utf-8",
        "latin1",
        "cp1252",
        "ISO-8859-1"
    ]

    for encoding in encodings:

        try:

            uploaded_file.seek(0)

            return pd.read_csv(
                uploaded_file,
                encoding=encoding
            )

        except UnicodeDecodeError:
            continue

    uploaded_file.seek(0)

    return pd.read_csv(
        uploaded_file,
        encoding="latin1",
        errors="ignore"
    )


def validate_dataframe(df):
    """
    Validate uploaded dataframe.
    """

    if df.empty:
        raise ValueError("Uploaded dataset is empty.")

    if df.shape[1] == 0:
        raise ValueError("Dataset contains no columns.")

    return True


def dataframe_summary(df):
    """
    Basic dataset information.
    """

    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "duplicates": int(df.duplicated().sum()),
        "missing": int(df.isnull().sum().sum()),
        "memory_usage": int(
            df.memory_usage(deep=True).sum()
        ),
    }