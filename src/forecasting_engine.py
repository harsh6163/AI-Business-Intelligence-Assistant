"""
=========================================================
Forecasting Engine
NexusBI AI
General-purpose time-series forecasting
=========================================================
"""

import pandas as pd
import numpy as np


# =========================================================
# DATE COLUMN DETECTION
# =========================================================

def detect_date_columns(df):

    date_columns = []

    for column in df.columns:

        # Already datetime
        if pd.api.types.is_datetime64_any_dtype(df[column]):
            date_columns.append(column)
            continue

        # Column name strongly suggests a date
        name = str(column).lower()

        date_keywords = [
            "date",
            "time",
            "day",
            "month",
            "year",
            "timestamp"
        ]

        if any(keyword in name for keyword in date_keywords):

            try:

                converted = pd.to_datetime(
                    df[column],
                    errors="coerce"
                )

                valid_ratio = converted.notna().mean()

                if valid_ratio >= 0.70:
                    date_columns.append(column)

            except Exception:
                pass

    return list(dict.fromkeys(date_columns))


# =========================================================
# NUMERIC COLUMN DETECTION
# =========================================================

def detect_numeric_columns(df):

    return list(
        df.select_dtypes(
            include=np.number
        ).columns
    )


# =========================================================
# PREPARE TIME SERIES
# =========================================================

def prepare_time_series(
    df,
    date_column,
    target_column,
    frequency="M"
):

    if date_column not in df.columns:
        raise ValueError(
            f"Date column '{date_column}' was not found."
        )

    if target_column not in df.columns:
        raise ValueError(
            f"Target column '{target_column}' was not found."
        )

    data = df[
        [date_column, target_column]
    ].copy()

    # Convert dates
    data[date_column] = pd.to_datetime(
        data[date_column],
        errors="coerce"
    )

    # Convert target to numeric
    data[target_column] = pd.to_numeric(
        data[target_column],
        errors="coerce"
    )

    # Remove invalid records
    data = data.dropna(
        subset=[
            date_column,
            target_column
        ]
    )

    if data.empty:
        raise ValueError(
            "No valid date and numeric target values were found."
        )

    # Sort chronologically
    data = data.sort_values(
        date_column
    )

    # Aggregate
    series = (
        data
        .set_index(date_column)[target_column]
        .resample(frequency)
        .sum()
        .reset_index()
    )

    series.columns = [
        "Date",
        "Actual"
    ]

    series = series.dropna()

    if len(series) < 3:
        raise ValueError(
            "At least 3 time periods are required for forecasting."
        )

    return series


# =========================================================
# LINEAR TREND FORECAST
# =========================================================

def linear_trend_forecast(
    series,
    periods
):

    if periods < 1:
        return pd.DataFrame(
            columns=[
                "Date",
                "Forecast"
            ]
        )

    historical = series.copy()

    y = historical["Actual"].astype(float).values

    x = np.arange(
        len(y),
        dtype=float
    )

    # Linear regression using numpy
    slope, intercept = np.polyfit(
        x,
        y,
        1
    )

    future_x = np.arange(
        len(y),
        len(y) + periods,
        dtype=float
    )

    forecast_values = (
        intercept
        + slope * future_x
    )

    # Estimate future dates
    if len(historical) >= 2:

        frequency_days = (
            historical["Date"].iloc[-1]
            - historical["Date"].iloc[-2]
        )

    else:

        frequency_days = pd.Timedelta(
            days=30
        )

    future_dates = []

    last_date = historical["Date"].iloc[-1]

    for i in range(1, periods + 1):

        future_dates.append(
            last_date
            + frequency_days * i
        )

    forecast = pd.DataFrame({
        "Date": future_dates,
        "Forecast": forecast_values
    })

    return forecast


# =========================================================
# MOVING AVERAGE FORECAST
# =========================================================

def moving_average_forecast(
    series,
    periods,
    window=3
):

    if periods < 1:
        return pd.DataFrame(
            columns=[
                "Date",
                "Forecast"
            ]
        )

    historical = series.copy()

    values = historical[
        "Actual"
    ].astype(float).tolist()

    window = max(
        1,
        min(window, len(values))
    )

    forecast_values = []

    working_values = values.copy()

    for _ in range(periods):

        recent = working_values[
            -window:
        ]

        prediction = float(
            np.mean(recent)
        )

        forecast_values.append(
            prediction
        )

        working_values.append(
            prediction
        )

    if len(historical) >= 2:

        frequency_days = (
            historical["Date"].iloc[-1]
            - historical["Date"].iloc[-2]
        )

    else:

        frequency_days = pd.Timedelta(
            days=30
        )

    last_date = historical[
        "Date"
    ].iloc[-1]

    future_dates = []

    for i in range(1, periods + 1):

        future_dates.append(
            last_date
            + frequency_days * i
        )

    return pd.DataFrame({
        "Date": future_dates,
        "Forecast": forecast_values
    })


# =========================================================
# FORECAST METRICS
# =========================================================

def forecast_statistics(
    historical,
    forecast
):

    actual = historical[
        "Actual"
    ].astype(float)

    predicted = forecast[
        "Forecast"
    ].astype(float)

    statistics = {

        "Historical Periods":
            int(len(historical)),

        "Forecast Periods":
            int(len(forecast)),

        "Historical Average":
            round(float(actual.mean()), 2),

        "Historical Minimum":
            round(float(actual.min()), 2),

        "Historical Maximum":
            round(float(actual.max()), 2),

        "Forecast Average":
            round(float(predicted.mean()), 2),

        "Forecast Minimum":
            round(float(predicted.min()), 2),

        "Forecast Maximum":
            round(float(predicted.max()), 2),

        "Last Actual Value":
            round(float(actual.iloc[-1]), 2),

        "First Forecast Value":
            round(float(predicted.iloc[0]), 2),

        "Forecast Change %":
            round(
                (
                    (
                        predicted.iloc[-1]
                        - actual.iloc[-1]
                    )
                    / abs(actual.iloc[-1])
                    * 100
                )
                if actual.iloc[-1] != 0
                else 0,
                2
            )
    }

    return statistics


# =========================================================
# FORECAST INSIGHTS
# =========================================================

def generate_forecast_insights(
    historical,
    forecast
):

    insights = []

    if historical.empty or forecast.empty:
        return insights

    last_actual = float(
        historical["Actual"].iloc[-1]
    )

    first_forecast = float(
        forecast["Forecast"].iloc[0]
    )

    final_forecast = float(
        forecast["Forecast"].iloc[-1]
    )

    historical_average = float(
        historical["Actual"].mean()
    )

    # Direction
    if final_forecast > last_actual:

        insights.append(
            "The forecast indicates an upward trend "
            "compared with the latest historical value."
        )

    elif final_forecast < last_actual:

        insights.append(
            "The forecast indicates a downward trend "
            "compared with the latest historical value."
        )

    else:

        insights.append(
            "The forecast remains relatively stable "
            "compared with the latest historical value."
        )

    # Average comparison
    if first_forecast > historical_average:

        insights.append(
            "The upcoming forecast begins above the "
            "historical average."
        )

    elif first_forecast < historical_average:

        insights.append(
            "The upcoming forecast begins below the "
            "historical average."
        )

    else:

        insights.append(
            "The upcoming forecast begins close to the "
            "historical average."
        )

    # Percentage change
    if last_actual != 0:

        change = (
            (
                final_forecast
                - last_actual
            )
            / abs(last_actual)
        ) * 100

        insights.append(
            f"The final forecast differs from the latest "
            f"actual value by approximately {change:.1f}%."
        )

    # Historical variability
    std = historical[
        "Actual"
    ].std()

    if pd.notna(std):

        if std > historical_average * 0.5:

            insights.append(
                "Historical values show relatively high "
                "variation, so forecasts should be interpreted "
                "with caution."
            )

        else:

            insights.append(
                "Historical values show relatively moderate "
                "variation."
            )

    return insights


# =========================================================
# COMPLETE FORECASTING PIPELINE
# =========================================================

def run_forecast(
    df,
    date_column,
    target_column,
    frequency="M",
    periods=6,
    method="Linear Trend"
):

    historical = prepare_time_series(
        df=df,
        date_column=date_column,
        target_column=target_column,
        frequency=frequency
    )

    if method == "Moving Average":

        forecast = moving_average_forecast(
            series=historical,
            periods=periods
        )

    else:

        forecast = linear_trend_forecast(
            series=historical,
            periods=periods
        )

    statistics = forecast_statistics(
        historical,
        forecast
    )

    insights = generate_forecast_insights(
        historical,
        forecast
    )

    return {
        "historical": historical,
        "forecast": forecast,
        "statistics": statistics,
        "insights": insights
    }


# =========================================================
# FORECAST DOWNLOAD
# =========================================================

def forecast_to_csv(
    historical,
    forecast
):

    historical_export = historical.copy()

    historical_export["Type"] = "Historical"

    historical_export = historical_export.rename(
        columns={
            "Actual": "Value"
        }
    )

    forecast_export = forecast.copy()

    forecast_export["Type"] = "Forecast"

    forecast_export = forecast_export.rename(
        columns={
            "Forecast": "Value"
        }
    )

    combined = pd.concat(
        [
            historical_export,
            forecast_export
        ],
        ignore_index=True
    )

    return combined.to_csv(
        index=False
    ).encode("utf-8")