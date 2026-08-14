"""
NexusBI Currency Conversion
Uses Frankfurter daily reference exchange rates.
https://frankfurter.dev/
"""

from __future__ import annotations

from datetime import date
from typing import Dict, Tuple

import requests
import streamlit as st


CURRENCY_OPTIONS: Dict[str, str] = {
    "USD ($)": "USD",
    "INR (₹)": "INR",
    "EUR (€)": "EUR",
    "GBP (£)": "GBP",
    "JPY (¥)": "JPY",
    "AUD (A$)": "AUD",
    "CAD (C$)": "CAD",
    "SGD (S$)": "SGD",
    "AED (د.إ)": "AED",
    "CHF (CHF)": "CHF",
}

CURRENCY_SYMBOLS: Dict[str, str] = {
    "USD": "$",
    "INR": "₹",
    "EUR": "€",
    "GBP": "£",
    "JPY": "¥",
    "AUD": "A$",
    "CAD": "C$",
    "SGD": "S$",
    "AED": "د.إ",
    "CHF": "CHF",
}


def currency_code_from_label(label: str) -> str:
    """Convert a Settings label such as 'INR (₹)' into 'INR'."""
    if label in CURRENCY_OPTIONS:
        return CURRENCY_OPTIONS[label]
    return str(label).split()[0].upper()


def currency_label_from_code(code: str) -> str:
    """Convert ISO code into the Settings label."""
    code = str(code).upper()
    for label, iso in CURRENCY_OPTIONS.items():
        if iso == code:
            return label
    return code


@st.cache_data(ttl=3600, show_spinner=False)
def get_exchange_rate(
    from_currency: str,
    to_currency: str,
) -> Tuple[float, str]:
    """
    Return (rate, rate_date).

    Frankfurter publishes daily reference rates. The API does not
    perform the conversion itself; NexusBI multiplies amount * rate.
    """
    source = str(from_currency).upper()
    target = str(to_currency).upper()

    if source == target:
        return 1.0, date.today().isoformat()

    url = f"https://api.frankfurter.dev/v2/rate/{source}/{target}"

    response = requests.get(
        url,
        timeout=10,
    )
    response.raise_for_status()

    payload = response.json()

    rate = float(payload["rate"])
    rate_date = str(payload.get("date", date.today().isoformat()))

    return rate, rate_date


def convert_amount(
    amount: float,
    from_currency: str,
    to_currency: str,
) -> Tuple[float, float, str]:
    """
    Convert an amount.

    Returns:
        converted_amount, exchange_rate, rate_date
    """
    rate, rate_date = get_exchange_rate(
        from_currency,
        to_currency,
    )

    return float(amount) * rate, rate, rate_date


def format_currency(
    amount: float,
    currency: str,
    decimals: int = 2,
) -> str:
    """Format a monetary value using the selected currency."""
    code = str(currency).upper()
    symbol = CURRENCY_SYMBOLS.get(code, code)

    decimals = max(0, int(decimals))

    return f"{symbol}{amount:,.{decimals}f}"


def convert_dataframe_column(
    df,
    column: str,
    from_currency: str,
    to_currency: str,
):
    """
    Return a copy with one monetary column converted.
    The original dataframe is never modified.
    """
    result = df.copy()

    numeric_values = result[column]
    numeric_values = __import__("pandas").to_numeric(
        numeric_values,
        errors="coerce",
    )

    rate, rate_date = get_exchange_rate(
        from_currency,
        to_currency,
    )

    result[column] = numeric_values * rate

    return result, rate, rate_date


def show_exchange_rate_info(
    from_currency: str,
    to_currency: str,
):
    """Display the exchange rate currently being used."""
    source = str(from_currency).upper()
    target = str(to_currency).upper()

    try:
        rate, rate_date = get_exchange_rate(
            source,
            target,
        )

        st.caption(
            f"💱 1 {source} = {rate:,.6f} {target}  "
            f"• Reference rate date: {rate_date}"
        )

    except Exception as exc:
        st.warning(
            "⚠️ Exchange-rate service is currently unavailable. "
            f"Original values will be preserved. ({exc})"
        )
