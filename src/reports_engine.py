"""
=========================================================
Reports Engine
NexusBI AI Business Intelligence Assistant
=========================================================
"""

import pandas as pd
import numpy as np


# =========================================================
# DATASET OVERVIEW
# =========================================================

def get_dataset_overview(df):

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "numeric_columns": int(
            len(df.select_dtypes(include=np.number).columns)
        ),
        "categorical_columns": int(
            len(
                df.select_dtypes(
                    include=["object", "category"]
                ).columns
            )
        ),
        "missing_values": int(
            df.isnull().sum().sum()
        ),
        "duplicate_rows": int(
            df.duplicated().sum()
        ),
        "memory_mb": round(
            df.memory_usage(deep=True).sum()
            / 1024**2,
            2
        )
    }


# =========================================================
# NUMERIC STATISTICS
# =========================================================

def get_numeric_statistics(df):

    numeric_df = df.select_dtypes(
        include=np.number
    )

    if numeric_df.empty:
        return pd.DataFrame()

    statistics = numeric_df.describe().T.reset_index()

    statistics = statistics.rename(
        columns={
            "index": "Column"
        }
    )

    return statistics.round(2)


# =========================================================
# CATEGORY ANALYSIS
# =========================================================

def get_category_analysis(df):

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns

    results = []

    for column in categorical_columns:

        unique_count = df[column].nunique(
            dropna=True
        )

        # Avoid huge ID-like columns
        if unique_count > 100:
            continue

        value_counts = (
            df[column]
            .value_counts(dropna=True)
            .head(10)
        )

        for category, count in value_counts.items():

            results.append(
                {
                    "Column": column,
                    "Category": str(category),
                    "Count": int(count)
                }
            )

    return pd.DataFrame(results)


# =========================================================
# DATA QUALITY
# =========================================================

def get_data_quality(df):

    total_cells = len(df) * len(df.columns)

    missing = int(
        df.isnull().sum().sum()
    )

    duplicates = int(
        df.duplicated().sum()
    )

    if total_cells == 0:

        health_score = 0

    else:

        missing_penalty = (
            missing / total_cells
        ) * 100

        duplicate_penalty = (
            duplicates / len(df) * 100
            if len(df) > 0
            else 0
        )

        health_score = max(
            0,
            round(
                100
                - missing_penalty
                - duplicate_penalty,
                2
            )
        )

    return {
        "health_score": health_score,
        "missing_values": missing,
        "duplicate_rows": duplicates
    }


# =========================================================
# AUTOMATIC NUMERIC INSIGHTS
# =========================================================

def get_numeric_insights(df):

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns

    insights = []

    for column in numeric_columns:

        series = df[column].dropna()

        if series.empty:
            continue

        total = series.sum()
        average = series.mean()
        minimum = series.min()
        maximum = series.max()

        insights.append(
            {
                "column": column,
                "total": float(total),
                "average": float(average),
                "minimum": float(minimum),
                "maximum": float(maximum)
            }
        )

    return insights


# =========================================================
# AUTOMATIC CATEGORY INSIGHTS
# =========================================================

def get_category_insights(df):

    insights = []

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns

    for column in categorical_columns:

        unique_count = df[column].nunique(
            dropna=True
        )

        # Ignore high-cardinality columns
        if unique_count == 0 or unique_count > 100:
            continue

        counts = df[column].value_counts(
            dropna=True
        )

        if counts.empty:
            continue

        top_category = counts.index[0]
        top_count = counts.iloc[0]

        insights.append(
            {
                "column": column,
                "top_category": str(
                    top_category
                ),
                "count": int(top_count)
            }
        )

    return insights


# =========================================================
# BUSINESS INSIGHTS
# =========================================================

def generate_business_insights(df):

    insights = []

    # -----------------------------------------------------
    # Dataset size
    # -----------------------------------------------------

    insights.append(
        f"The dataset contains {len(df):,} rows "
        f"and {len(df.columns):,} columns."
    )

    # -----------------------------------------------------
    # Missing values
    # -----------------------------------------------------

    missing = int(
        df.isnull().sum().sum()
    )

    if missing == 0:

        insights.append(
            "The dataset contains no missing values."
        )

    else:

        insights.append(
            f"The dataset contains {missing:,} "
            "missing values that may require cleaning."
        )

    # -----------------------------------------------------
    # Duplicates
    # -----------------------------------------------------

    duplicates = int(
        df.duplicated().sum()
    )

    if duplicates == 0:

        insights.append(
            "No duplicate rows were detected."
        )

    else:

        insights.append(
            f"{duplicates:,} duplicate rows "
            "were detected."
        )

    # -----------------------------------------------------
    # Numeric columns
    # -----------------------------------------------------

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns

    for column in numeric_columns[:10]:

        series = df[column].dropna()

        if series.empty:
            continue

        total = series.sum()

        average = series.mean()

        insights.append(
            f"{column}: total is "
            f"{total:,.2f} and average is "
            f"{average:,.2f}."
        )

    # -----------------------------------------------------
    # Categories
    # -----------------------------------------------------

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns

    for column in categorical_columns:

        unique_count = df[column].nunique(
            dropna=True
        )

        if unique_count == 0 or unique_count > 100:
            continue

        counts = df[column].value_counts(
            dropna=True
        )

        if counts.empty:
            continue

        top_category = counts.index[0]

        top_count = counts.iloc[0]

        insights.append(
            f"{column}: '{top_category}' "
            f"is the most frequent category "
            f"with {top_count:,} records."
        )

        # Only a few useful categories
        if len(insights) >= 15:
            break

    return insights


# =========================================================
# COMPLETE REPORT DATA
# =========================================================

def build_report_data(df):

    return {
        "overview": get_dataset_overview(df),
        "numeric_statistics": get_numeric_statistics(df),
        "category_analysis": get_category_analysis(df),
        "quality": get_data_quality(df),
        "numeric_insights": get_numeric_insights(df),
        "category_insights": get_category_insights(df),
        "business_insights": generate_business_insights(df)
    }


# =========================================================
# CSV EXPORT
# =========================================================

def dataframe_to_csv(df):

    return df.to_csv(
        index=False
    ).encode("utf-8")