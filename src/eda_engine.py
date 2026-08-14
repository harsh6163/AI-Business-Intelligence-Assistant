"""
=========================================================
EDA Engine
NexusBI AI
General-purpose Exploratory Data Analysis
=========================================================
"""

import pandas as pd
import numpy as np


# =========================================================
# DATASET OVERVIEW
# =========================================================

def dataset_overview(df):

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "numeric_columns": int(
            len(df.select_dtypes(include=np.number).columns)
        ),
        "categorical_columns": int(
            len(
                df.select_dtypes(
                    include=["object", "category", "bool"]
                ).columns
            )
        ),
        "datetime_columns": int(
            len(
                df.select_dtypes(
                    include=["datetime", "datetime64[ns]"]
                ).columns
            )
        ),
        "missing_values": int(
            df.isna().sum().sum()
        ),
        "duplicate_rows": int(
            df.duplicated().sum()
        )
    }


# =========================================================
# COLUMN INFORMATION
# =========================================================

def column_information(df):

    records = []

    for column in df.columns:

        records.append({
            "Column": column,
            "Data Type": str(df[column].dtype),
            "Unique Values": int(df[column].nunique(dropna=True)),
            "Missing Values": int(df[column].isna().sum()),
            "Missing %": round(
                df[column].isna().mean() * 100,
                2
            )
        })

    return pd.DataFrame(records)


# =========================================================
# NUMERIC STATISTICS
# =========================================================

def numeric_statistics(df):

    numeric_df = df.select_dtypes(
        include=np.number
    )

    if numeric_df.empty:
        return pd.DataFrame()

    stats = numeric_df.describe().T.reset_index()

    stats = stats.rename(
        columns={
            "index": "Column"
        }
    )

    return stats


# =========================================================
# CATEGORICAL SUMMARY
# =========================================================

def categorical_summary(df):

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns

    results = []

    for column in categorical_columns:

        series = df[column]

        results.append({
            "Column": column,
            "Unique Values": int(
                series.nunique(dropna=True)
            ),
            "Most Common": (
                series.mode().iloc[0]
                if not series.mode().empty
                else "N/A"
            ),
            "Most Common Count": int(
                series.value_counts(
                    dropna=True
                ).iloc[0]
            )
            if not series.dropna().empty
            else 0
        })

    return pd.DataFrame(results)


# =========================================================
# CORRELATION
# =========================================================

def correlation_matrix(df):

    numeric_df = df.select_dtypes(
        include=np.number
    )

    if numeric_df.shape[1] < 2:
        return pd.DataFrame()

    return numeric_df.corr()


# =========================================================
# TOP CATEGORIES
# =========================================================

def category_counts(df, column, top_n=10):

    if column not in df.columns:
        return pd.DataFrame()

    counts = (
        df[column]
        .value_counts(dropna=False)
        .head(top_n)
        .reset_index()
    )

    counts.columns = [
        column,
        "Count"
    ]

    return counts


# =========================================================
# NUMERIC DISTRIBUTION
# =========================================================

def numeric_distribution(df, column):

    if column not in df.columns:
        return pd.DataFrame()

    if not pd.api.types.is_numeric_dtype(
        df[column]
    ):
        return pd.DataFrame()

    return df[[column]].dropna()


# =========================================================
# DATE DETECTION
# =========================================================

def detect_date_columns(df):

    date_columns = []

    for column in df.columns:

        if pd.api.types.is_datetime64_any_dtype(
            df[column]
        ):
            date_columns.append(column)

        elif "date" in column.lower():

            try:

                converted = pd.to_datetime(
                    df[column],
                    errors="coerce"
                )

                valid_ratio = converted.notna().mean()

                if valid_ratio >= 0.7:
                    date_columns.append(column)

            except Exception:
                pass

    return list(dict.fromkeys(date_columns))


# =========================================================
# AUTO EDA INSIGHTS
# =========================================================

def generate_eda_insights(df):

    insights = []

    rows, columns = df.shape

    insights.append(
        f"Dataset contains {rows:,} rows and {columns:,} columns."
    )

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns

    insights.append(
        f"The dataset contains {len(numeric_columns)} numeric "
        f"and {len(categorical_columns)} categorical columns."
    )

    missing = int(
        df.isna().sum().sum()
    )

    if missing == 0:

        insights.append(
            "No missing values were detected."
        )

    else:

        insights.append(
            f"The dataset contains {missing:,} missing values."
        )

    duplicates = int(
        df.duplicated().sum()
    )

    if duplicates == 0:

        insights.append(
            "No duplicate rows were detected."
        )

    else:

        insights.append(
            f"{duplicates:,} duplicate rows were detected."
        )

    # Highest variation numeric column
    if len(numeric_columns) > 0:

        try:

            std_values = df[
                numeric_columns
            ].std(numeric_only=True)

            std_values = std_values.dropna()

            if not std_values.empty:

                column = std_values.idxmax()

                insights.append(
                    f"'{column}' has the highest standard deviation "
                    f"among numeric variables."
                )

        except Exception:
            pass

    # Highest cardinality categorical column
    if len(categorical_columns) > 0:

        try:

            cardinality = {
                col: df[col].nunique(
                    dropna=True
                )
                for col in categorical_columns
            }

            highest = max(
                cardinality,
                key=cardinality.get
            )

            insights.append(
                f"'{highest}' has the highest number of "
                f"unique categorical values."
            )

        except Exception:
            pass

    # Correlation insight
    if len(numeric_columns) >= 2:

        try:

            corr = df[
                numeric_columns
            ].corr()

            pairs = []

            for i in range(len(corr.columns)):

                for j in range(i + 1, len(corr.columns)):

                    value = corr.iloc[i, j]

                    if pd.notna(value):

                        pairs.append(
                            (
                                abs(value),
                                value,
                                corr.columns[i],
                                corr.columns[j]
                            )
                        )

            if pairs:

                pairs.sort(
                    reverse=True
                )

                _, value, col1, col2 = pairs[0]

                insights.append(
                    f"The strongest linear relationship is between "
                    f"'{col1}' and '{col2}' "
                    f"(correlation: {value:.2f})."
                )

        except Exception:
            pass

    return insights


# =========================================================
# COMPLETE EDA ANALYSIS
# =========================================================

def run_eda(df):

    return {
        "overview": dataset_overview(df),
        "column_information": column_information(df),
        "numeric_statistics": numeric_statistics(df),
        "categorical_summary": categorical_summary(df),
        "correlation": correlation_matrix(df),
        "date_columns": detect_date_columns(df),
        "insights": generate_eda_insights(df)
    }