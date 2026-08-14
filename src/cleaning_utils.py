"""
Cleaning Utilities
NexusBI AI
"""

import pandas as pd
import numpy as np


# ==========================================================
# FORMAT MEMORY
# ==========================================================

def format_memory(bytes_size):

    kb = 1024
    mb = kb * 1024
    gb = mb * 1024

    if bytes_size >= gb:
        return f"{bytes_size / gb:.2f} GB"

    if bytes_size >= mb:
        return f"{bytes_size / mb:.2f} MB"

    if bytes_size >= kb:
        return f"{bytes_size / kb:.2f} KB"

    return f"{bytes_size} B"


# ==========================================================
# DATASET MEMORY
# ==========================================================

def dataset_memory(df):

    memory = df.memory_usage(deep=True).sum()

    return format_memory(memory)


# ==========================================================
# DATASET QUALITY SCORE
# ==========================================================

def quality_score(df):

    score = 100

    missing = df.isna().sum().sum()

    duplicates = df.duplicated().sum()

    rows = len(df)

    if rows == 0:
        return 0

    score -= (missing / rows) * 30

    score -= (duplicates / rows) * 20

    score = max(score, 0)

    return round(score, 1)


# ==========================================================
# NUMERIC COLUMNS
# ==========================================================

def numeric_columns(df):

    return list(

        df.select_dtypes(

            include=np.number

        ).columns

    )


# ==========================================================
# CATEGORICAL COLUMNS
# ==========================================================

def categorical_columns(df):

    return list(

        df.select_dtypes(

            exclude=np.number

        ).columns

    )


# ==========================================================
# DATE COLUMNS
# ==========================================================

def detect_date_columns(df):

    dates = []

    for col in df.columns:

        try:

            converted = pd.to_datetime(

                df[col],

                errors="coerce"

            )

            if converted.notna().sum() > len(df) * 0.8:

                dates.append(col)

        except Exception:

            pass

    return dates


# ==========================================================
# COLUMN INFORMATION
# ==========================================================

def column_information(df):

    info = pd.DataFrame({

        "Column": df.columns,

        "Data Type": df.dtypes.astype(str),

        "Missing Values": df.isna().sum(),

        "Unique Values": df.nunique()

    })

    return info


# ==========================================================
# MISSING VALUE PERCENTAGE
# ==========================================================

def missing_percentage(df):

    return (

        df.isna().sum()

        / len(df)

        * 100

    ).round(2)


# ==========================================================
# DUPLICATE COUNT
# ==========================================================

def duplicate_count(df):

    return int(

        df.duplicated().sum()

    )


# ==========================================================
# DATASET SHAPE
# ==========================================================

def dataset_shape(df):

    return df.shape


# ==========================================================
# DATA PREVIEW
# ==========================================================

def preview(df, rows=10):

    return df.head(rows)


# ==========================================================
# RANDOM SAMPLE
# ==========================================================

def random_sample(df, rows=10):

    if len(df) <= rows:

        return df

    return df.sample(

        rows,

        random_state=42

    )


# ==========================================================
# DATA TYPES COUNT
# ==========================================================

def datatype_summary(df):

    return df.dtypes.value_counts()


# ==========================================================
# CHECK IF DATASET IS CLEAN
# ==========================================================

def is_clean(df):

    return (

        df.isna().sum().sum() == 0

        and

        df.duplicated().sum() == 0

    )


# ==========================================================
# DATASET REPORT
# ==========================================================

def dataset_report(df):

    rows, cols = df.shape

    return {

        "Rows": rows,

        "Columns": cols,

        "Missing": int(

            df.isna().sum().sum()

        ),

        "Duplicates": int(

            df.duplicated().sum()

        ),

        "Memory": dataset_memory(df),

        "Quality Score": quality_score(df)

    }