"""
=========================================================
Data Cleaning Module
NexusBI AI Business Intelligence Assistant
=========================================================

Robust, dataset-agnostic cleaning utilities.

Design goals:
- Never mutate the user's original dataframe.
- Work with numeric, text, categorical, boolean and datetime data.
- Avoid PyArrow/Streamlit display problems caused by mixed/category data.
- Gracefully handle empty dataframes and all-null columns.
- Keep existing function names compatible with the rest of the app.
"""

from io import BytesIO

import numpy as np
import pandas as pd


# =========================================================
# INTERNAL HELPERS
# =========================================================

def _copy_df(df):
    """Return a safe dataframe copy."""
    if df is None:
        return pd.DataFrame()

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    return df.copy(deep=True)


def _safe_numeric_series(series):
    """Convert a series to numeric where possible without mutating it."""
    return pd.to_numeric(series, errors="coerce")


def _is_identifier_column(column):
    """Detect columns that should generally remain text."""
    name = str(column).strip().lower()

    keywords = (
        "id",
        "identifier",
        "invoice",
        "order",
        "customer",
        "product_code",
        "sku",
        "zip",
        "postal",
        "phone",
        "account",
        "code",
    )

    return any(
        name == key
        or name.startswith(key + "_")
        or name.endswith("_" + key)
        or key in name
        for key in keywords
    )


def _is_date_like_name(column):
    """Detect columns whose names strongly suggest dates."""
    name = str(column).strip().lower()

    keywords = (
        "date",
        "datetime",
        "timestamp",
        "time",
        "month",
        "year",
    )

    return any(keyword in name for keyword in keywords)


def _safe_mode(series):
    """Return the first mode, or None when no mode exists."""
    mode = series.dropna().mode()

    if mode.empty:
        return None

    return mode.iloc[0]


# =========================================================
# DATASET PROFILING
# =========================================================

def profile_dataset(df):
    """Generate a robust dataset cleaning profile."""

    df = _copy_df(df)

    numeric_columns = list(
        df.select_dtypes(include=np.number).columns
    )

    categorical_columns = list(
        df.select_dtypes(
            include=["object", "category", "string", "bool"]
        ).columns
    )

    datetime_columns = list(
        df.select_dtypes(
            include=["datetime", "datetimetz"]
        ).columns
    )

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "datetime_columns": datetime_columns,
    }


# =========================================================
# MISSING VALUES
# =========================================================

def get_missing_columns(df):
    """Return a Series containing only columns with missing values."""

    df = _copy_df(df)

    if df.empty and len(df.columns) == 0:
        return pd.Series(dtype="int64")

    missing = df.isna().sum()

    return missing[missing > 0]


def get_missing_summary(df):
    """Return missing-value count and percentage for every column."""

    df = _copy_df(df)

    row_count = len(df)

    summary = pd.DataFrame(
        {
            "Column": df.columns.astype(str),
            "Missing Values": df.isna().sum().values,
        }
    )

    if row_count > 0:
        summary["Percentage"] = (
            summary["Missing Values"] / row_count * 100
        ).round(2)
    else:
        summary["Percentage"] = 0.0

    return summary.sort_values(
        by="Missing Values",
        ascending=False,
        ignore_index=True,
    )


# =========================================================
# FILL MISSING VALUES
# =========================================================

def fill_missing_values(df, strategy_dict):
    """
    Fill missing values using selected strategies.

    Supported:
    Mean, Median, Mode, Zero, Unknown, Drop, Keep
    """

    cleaned_df = _copy_df(df)

    if not strategy_dict:
        return cleaned_df

    for column, strategy in strategy_dict.items():

        if column not in cleaned_df.columns:
            continue

        strategy = str(strategy).strip().title()

        series = cleaned_df[column]

        if strategy == "Keep":
            continue

        if strategy == "Drop":
            cleaned_df = cleaned_df.dropna(
                subset=[column]
            )
            continue

        if strategy == "Mean":
            if pd.api.types.is_numeric_dtype(series):
                value = series.mean()
                if not pd.isna(value):
                    cleaned_df[column] = series.fillna(value)
            continue

        if strategy == "Median":
            if pd.api.types.is_numeric_dtype(series):
                value = series.median()
                if not pd.isna(value):
                    cleaned_df[column] = series.fillna(value)
            continue

        if strategy == "Mode":
            value = _safe_mode(series)
            if value is not None:
                cleaned_df[column] = series.fillna(value)
            continue

        if strategy == "Zero":
            if pd.api.types.is_numeric_dtype(series):
                cleaned_df[column] = series.fillna(0)
            else:
                # Zero is meaningful for numeric data only.
                cleaned_df[column] = series.fillna("0")
            continue

        if strategy == "Unknown":
            # Convert category safely before inserting a new category.
            if isinstance(series.dtype, pd.CategoricalDtype):
                cleaned_df[column] = (
                    series.astype("object").fillna("Unknown")
                )
            else:
                cleaned_df[column] = series.fillna("Unknown")

    return cleaned_df


# =========================================================
# AUTO RECOMMEND STRATEGY
# =========================================================

def recommend_strategy(df, column):
    """Recommend a conservative missing-value strategy."""

    df = _copy_df(df)

    if column not in df.columns:
        return "Keep"

    if len(df) == 0 or df[column].isna().sum() == 0:
        return "Keep"

    dtype = df[column].dtype

    missing_percent = (
        df[column].isna().mean() * 100
    )

    if pd.api.types.is_numeric_dtype(dtype):

        if missing_percent < 5:
            return "Mean"

        if missing_percent < 20:
            return "Median"

        return "Keep"

    if (
        pd.api.types.is_datetime64_any_dtype(dtype)
        or pd.api.types.is_bool_dtype(dtype)
    ):
        return "Mode"

    return "Mode"


# =========================================================
# DUPLICATE ROWS
# =========================================================

def remove_duplicates(df):
    """Remove exact duplicate rows."""

    cleaned_df = _copy_df(df)

    before = len(cleaned_df)

    cleaned_df = cleaned_df.drop_duplicates(
        keep="first"
    ).reset_index(drop=True)

    removed = before - len(cleaned_df)

    return cleaned_df, int(removed)


# =========================================================
# DATA TYPE OPTIMIZATION
# =========================================================

def optimize_data_types(df):
    """
    Safely optimize dtypes.

    Text columns are not aggressively converted to category.
    This avoids the common Streamlit/PyArrow mixed-category error.
    """

    cleaned_df = _copy_df(df)

    optimized_columns = []

    for col in cleaned_df.columns:

        series = cleaned_df[col]

        # Numeric downcasting
        if pd.api.types.is_integer_dtype(series):
            try:
                converted = pd.to_numeric(
                    series,
                    downcast="integer",
                )
                cleaned_df[col] = converted
                optimized_columns.append(col)
            except Exception:
                pass

        elif pd.api.types.is_float_dtype(series):
            try:
                converted = pd.to_numeric(
                    series,
                    downcast="float",
                )
                cleaned_df[col] = converted
                optimized_columns.append(col)
            except Exception:
                pass

        # Normalize categories to object for safe display.
        elif isinstance(series.dtype, pd.CategoricalDtype):
            try:
                cleaned_df[col] = series.astype("object")
                optimized_columns.append(col)
            except Exception:
                pass

    return cleaned_df, optimized_columns


# =========================================================
# DATE CONVERSION
# =========================================================

def convert_date_columns(df):
    """
    Convert strongly date-like columns to datetime.

    Existing datetime columns are preserved.
    Object columns are converted only when their names strongly
    suggest a date/time field.
    """

    cleaned_df = _copy_df(df)

    converted = []

    for col in cleaned_df.columns:

        series = cleaned_df[col]

        if pd.api.types.is_datetime64_any_dtype(series):
            continue

        if not _is_date_like_name(col):
            continue

        if not (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ):
            continue

        try:
            parsed = pd.to_datetime(
                series,
                errors="coerce",
            )

            non_null_original = series.notna().sum()

            if non_null_original == 0:
                continue

            parsed_valid = parsed.notna().sum()

            # Require at least 70% successful parsing so that a
            # normal text column named "yearly_notes" is not destroyed.
            if parsed_valid / non_null_original >= 0.70:
                cleaned_df[col] = parsed
                converted.append(col)

        except Exception:
            pass

    return cleaned_df, converted


# =========================================================
# IQR OUTLIER DETECTION
# =========================================================

def detect_outliers_iqr(df):
    """Return outlier counts for numeric columns using IQR."""

    df = _copy_df(df)
    outliers = {}

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns

    for col in numeric_columns:

        series = _safe_numeric_series(df[col]).dropna()

        if series.empty:
            outliers[col] = 0
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        if pd.isna(iqr) or iqr == 0:
            outliers[col] = 0
            continue

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        count = (
            (series < lower)
            | (series > upper)
        ).sum()

        outliers[col] = int(count)

    return outliers


# =========================================================
# Z SCORE OUTLIERS
# =========================================================

def detect_outliers_zscore(df, threshold=3):
    """Return outlier counts using the Z-score method."""

    df = _copy_df(df)
    outliers = {}

    try:
        threshold = float(threshold)
    except (TypeError, ValueError):
        threshold = 3.0

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns

    for col in numeric_columns:

        series = _safe_numeric_series(df[col])

        std = series.std()

        if pd.isna(std) or std == 0:
            outliers[col] = 0
            continue

        z_scores = (
            (series - series.mean()) / std
        )

        outliers[col] = int(
            (z_scores.abs() > threshold).sum()
        )

    return outliers


# =========================================================
# REMOVE OUTLIERS (IQR)
# =========================================================

def remove_outliers_iqr(df):
    """Remove rows containing IQR outliers in numeric columns."""

    cleaned_df = _copy_df(df)

    numeric_columns = cleaned_df.select_dtypes(
        include=np.number
    ).columns

    if len(numeric_columns) == 0:
        return cleaned_df

    mask = pd.Series(
        True,
        index=cleaned_df.index,
    )

    for col in numeric_columns:

        series = _safe_numeric_series(
            cleaned_df[col]
        )

        valid = series.dropna()

        if valid.empty:
            continue

        q1 = valid.quantile(0.25)
        q3 = valid.quantile(0.75)
        iqr = q3 - q1

        if pd.isna(iqr) or iqr == 0:
            continue

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        column_mask = (
            series.isna()
            | series.between(lower, upper)
        )

        mask &= column_mask

    return cleaned_df.loc[mask].reset_index(
        drop=True
    )


# =========================================================
# CAP OUTLIERS
# =========================================================

def cap_outliers(df):
    """Cap numeric values to their IQR bounds."""

    cleaned_df = _copy_df(df)

    numeric_columns = cleaned_df.select_dtypes(
        include=np.number
    ).columns

    for col in numeric_columns:

        series = cleaned_df[col]

        valid = series.dropna()

        if valid.empty:
            continue

        q1 = valid.quantile(0.25)
        q3 = valid.quantile(0.75)
        iqr = q3 - q1

        if pd.isna(iqr) or iqr == 0:
            continue

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        cleaned_df[col] = series.clip(
            lower=lower,
            upper=upper,
        )

    return cleaned_df


# =========================================================
# CLEANING REPORT
# =========================================================

def generate_cleaning_report(original_df, cleaned_df):
    """Generate reliable before/after cleaning statistics."""

    original_df = _copy_df(original_df)
    cleaned_df = _copy_df(cleaned_df)

    original_duplicates = int(
        original_df.duplicated().sum()
    )

    cleaned_duplicates = int(
        cleaned_df.duplicated().sum()
    )

    return {
        "Original Rows": int(len(original_df)),
        "Cleaned Rows": int(len(cleaned_df)),
        "Rows Removed": int(
            len(original_df) - len(cleaned_df)
        ),
        "Original Columns": int(len(original_df.columns)),
        "Cleaned Columns": int(len(cleaned_df.columns)),
        "Original Missing Values": int(
            original_df.isna().sum().sum()
        ),
        "Remaining Missing Values": int(
            cleaned_df.isna().sum().sum()
        ),
        "Duplicate Rows Removed": max(
            original_duplicates - cleaned_duplicates,
            0,
        ),
        "Memory Before (MB)": round(
            original_df.memory_usage(
                deep=True
            ).sum() / 1024**2,
            2,
        ),
        "Memory After (MB)": round(
            cleaned_df.memory_usage(
                deep=True
            ).sum() / 1024**2,
            2,
        ),
    }


# =========================================================
# CLEANING SUMMARY DATAFRAME
# =========================================================

def cleaning_summary_dataframe(report):
    """Convert a cleaning report dictionary to a dataframe."""

    if not report:
        return pd.DataFrame(
            columns=["Metric", "Value"]
        )

    return pd.DataFrame(
        {
            "Metric": list(report.keys()),
            "Value": list(report.values()),
        }
    )


# =========================================================
# SMART CLEANING RECOMMENDATIONS
# =========================================================

def smart_recommendations(df):
    """Generate dataset-aware cleaning recommendations."""

    df = _copy_df(df)

    if df.empty:
        return [
            "Dataset is empty. Upload or load rows before cleaning."
        ]

    recommendations = []

    missing = int(df.isna().sum().sum())
    duplicates = int(df.duplicated().sum())

    if missing > 0:
        recommendations.append(
            f"Dataset contains {missing:,} missing values."
        )

    if duplicates > 0:
        recommendations.append(
            f"Dataset contains {duplicates:,} duplicate rows."
        )

    outliers = detect_outliers_iqr(df)

    for col, count in outliers.items():
        if count > 0:
            recommendations.append(
                f"{col} contains {count:,} potential IQR outliers."
            )

    date_candidates = [
        col
        for col in df.columns
        if _is_date_like_name(col)
    ]

    if date_candidates:
        recommendations.append(
            "Date-like columns were detected and can be standardized."
        )

    if len(recommendations) == 0:
        recommendations.append(
            "Dataset looks clean. No major issues detected."
        )

    return recommendations


# =========================================================
# DOWNLOAD CLEAN DATASET
# =========================================================

def dataframe_to_csv(df):
    """Convert dataframe to UTF-8 CSV bytes."""

    df = _copy_df(df)

    return df.to_csv(
        index=False
    ).encode("utf-8")


# =========================================================
# DATASET HEALTH SCORE
# =========================================================

def dataset_health_score(df):
    """
    Calculate a 0-100 dataset health score.

    Missing values and duplicate rows reduce the score.
    """

    df = _copy_df(df)

    if df.empty or len(df.columns) == 0:
        return 0.0

    total_cells = len(df) * len(df.columns)

    if total_cells <= 0:
        return 0.0

    missing = int(
        df.isna().sum().sum()
    )

    duplicates = int(
        df.duplicated().sum()
    )

    missing_penalty = (
        missing / total_cells * 100
    )

    duplicate_penalty = (
        duplicates / len(df) * 100
        if len(df)
        else 0
    )

    score = 100 - missing_penalty - duplicate_penalty

    return round(
        max(min(score, 100), 0),
        2,
    )


# =========================================================
# COMPLETE CLEANING PIPELINE
# =========================================================

def auto_clean_dataset(df):
    """
    Automatically clean a dataset conservatively.

    Order:
    1. Convert date-like columns
    2. Fill missing values
    3. Remove duplicates
    4. Optimize safe dtypes
    """

    cleaned_df = _copy_df(df)

    if cleaned_df.empty:
        return cleaned_df

    # Convert dates before missing-value strategies.
    cleaned_df, _ = convert_date_columns(
        cleaned_df
    )

    strategies = {}

    for col in get_missing_columns(
        cleaned_df
    ).index:

        strategies[col] = recommend_strategy(
            cleaned_df,
            col,
        )

    cleaned_df = fill_missing_values(
        cleaned_df,
        strategies,
    )

    cleaned_df, _ = remove_duplicates(
        cleaned_df
    )

    cleaned_df, _ = optimize_data_types(
        cleaned_df
    )

    return cleaned_df.reset_index(
        drop=True
    )


# =========================================================
# RENAME COLUMNS
# =========================================================

def rename_columns(df, rename_dict):
    """Rename selected columns safely."""

    cleaned_df = _copy_df(df)

    if not rename_dict:
        return cleaned_df

    cleaned_df.rename(
        columns=rename_dict,
        inplace=True,
    )

    return cleaned_df


# =========================================================
# DROP SELECTED COLUMNS
# =========================================================

def drop_columns(df, columns):
    """Drop selected columns safely."""

    cleaned_df = _copy_df(df)

    if not columns:
        return cleaned_df

    cleaned_df.drop(
        columns=list(columns),
        errors="ignore",
        inplace=True,
    )

    return cleaned_df


# =========================================================
# TEXT CLEANING
# =========================================================

def clean_text_column(df, column, method="strip"):
    """
    Clean a text column.

    Methods:
    strip, lower, upper, title
    """

    cleaned_df = _copy_df(df)

    if column not in cleaned_df.columns:
        return cleaned_df

    method = str(method).strip().lower()

    # Preserve missing values instead of converting NaN to "nan".
    series = cleaned_df[column]

    if isinstance(series.dtype, pd.CategoricalDtype):
        series = series.astype("object")

    text = series.astype("string")

    if method == "strip":
        text = text.str.strip()

    elif method == "lower":
        text = text.str.lower()

    elif method == "upper":
        text = text.str.upper()

    elif method == "title":
        text = text.str.title()

    cleaned_df[column] = text

    return cleaned_df


# =========================================================
# EXPORT TO EXCEL
# =========================================================

def dataframe_to_excel(df):
    """Convert dataframe to Excel bytes."""

    df = _copy_df(df)

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl",
    ) as writer:

        df.to_excel(
            writer,
            index=False,
        )

    output.seek(0)

    return output.getvalue()