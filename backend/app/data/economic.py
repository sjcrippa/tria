"""Economic data ingestion from FRED (Federal Reserve Economic Data)."""

import pandas as pd
from datetime import datetime, timedelta
from app.config import settings

# Key economic indicators to track
TRACKED_SERIES = {
    "GDP": "Gross Domestic Product",
    "CPIAUCSL": "Consumer Price Index (Inflation)",
    "UNRATE": "Unemployment Rate",
    "FEDFUNDS": "Federal Funds Rate",
    "DGS10": "10-Year Treasury Rate",
    "DGS2": "2-Year Treasury Rate",
    "T10Y2Y": "10Y-2Y Treasury Spread (Yield Curve)",
    "VIXCLS": "VIX Volatility Index",
    "DTWEXBGS": "Trade Weighted US Dollar Index",
    "M2SL": "M2 Money Supply",
    "UMCSENT": "Consumer Sentiment (U. Michigan)",
    "PAYEMS": "Nonfarm Payrolls",
}


def fetch_fred_series(
    series_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Fetch a FRED time series.

    Args:
        series_id: FRED series ID (e.g., 'GDP', 'CPIAUCSL')
        start_date: Start date (YYYY-MM-DD). Defaults to 2 years ago.
        end_date: End date (YYYY-MM-DD). Defaults to today.
    """
    if not settings.FRED_API_KEY:
        return pd.DataFrame()

    from fredapi import Fred

    fred = Fred(api_key=settings.FRED_API_KEY)

    if not start_date:
        start_date = (datetime.now() - timedelta(days=730)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")

    series = fred.get_series(series_id, start_date, end_date)

    if series is None or series.empty:
        return pd.DataFrame()

    df = series.reset_index()
    df.columns = ["timestamp", "value"]
    df["series_id"] = series_id
    df["name"] = TRACKED_SERIES.get(series_id, series_id)
    return df


def fetch_all_tracked_series() -> dict[str, pd.DataFrame]:
    """Fetch all tracked economic indicators."""
    results = {}
    for series_id in TRACKED_SERIES:
        try:
            df = fetch_fred_series(series_id)
            if not df.empty:
                results[series_id] = df
        except Exception as e:
            print(f"Error fetching {series_id}: {e}")
    return results


def get_latest_values() -> list[dict]:
    """Get latest value for each tracked indicator."""
    if not settings.FRED_API_KEY:
        return []

    from fredapi import Fred

    fred = Fred(api_key=settings.FRED_API_KEY)
    results = []

    for series_id, name in TRACKED_SERIES.items():
        try:
            series = fred.get_series(series_id)
            if series is not None and not series.empty:
                latest = series.dropna().iloc[-1]
                results.append(
                    {
                        "series_id": series_id,
                        "name": name,
                        "value": float(latest),
                        "timestamp": str(series.dropna().index[-1]),
                    }
                )
        except Exception:
            continue

    return results
