"""Geopolitical event data from GDELT."""

import httpx
import pandas as pd
from datetime import datetime, timedelta


GDELT_DOC_API = "https://api.gdeltproject.org/api/v2/doc/doc"


async def fetch_geopolitical_events(
    query: str = "economy OR trade war OR sanctions OR interest rate OR central bank",
    mode: str = "ArtList",
    max_records: int = 50,
    timespan: str = "7d",
) -> list[dict]:
    """Fetch geopolitical/economic events from GDELT DOC API.

    Args:
        query: Search query (GDELT query syntax)
        mode: ArtList (articles), TimelineVol (volume timeline), ToneChart
        max_records: Maximum number of records
        timespan: Time span to search (e.g., '7d', '24h')
    """
    params = {
        "query": query,
        "mode": mode,
        "maxrecords": str(max_records),
        "timespan": timespan,
        "format": "json",
        "sort": "DateDesc",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(GDELT_DOC_API, params=params)
        response.raise_for_status()
        data = response.json()

    articles = data.get("articles", [])
    return [
        {
            "title": a.get("title", ""),
            "source_url": a.get("url", ""),
            "source": a.get("domain", ""),
            "language": a.get("language", ""),
            "countries": a.get("sourcecountry", ""),
            "tone": a.get("tone", 0),
            "event_date": a.get("seendate", ""),
        }
        for a in articles
    ]


async def fetch_tone_timeline(
    query: str = "global economy",
    timespan: str = "30d",
) -> list[dict]:
    """Fetch tone/sentiment timeline from GDELT."""
    params = {
        "query": query,
        "mode": "TimelineTone",
        "timespan": timespan,
        "format": "json",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(GDELT_DOC_API, params=params)
        response.raise_for_status()
        data = response.json()

    timeline = data.get("timeline", [])
    if not timeline:
        return []

    # GDELT returns nested timeline data
    results = []
    for series in timeline:
        for point in series.get("data", []):
            results.append(
                {
                    "date": point.get("date", ""),
                    "value": point.get("value", 0),
                    "series": series.get("series", ""),
                }
            )
    return results


async def fetch_market_relevant_events(
    countries: list[str] | None = None,
) -> list[dict]:
    """Fetch events relevant to financial markets."""
    queries = [
        "federal reserve OR ECB OR interest rate decision",
        "trade war OR tariffs OR sanctions",
        "GDP growth OR recession OR inflation data",
        "oil price OR OPEC OR energy crisis",
        "geopolitical conflict OR military OR war",
    ]

    all_events = []
    for q in queries:
        try:
            events = await fetch_geopolitical_events(query=q, max_records=10, timespan="3d")
            all_events.extend(events)
        except Exception as e:
            print(f"GDELT query failed for '{q}': {e}")

    # Sort by date, deduplicate by URL
    seen_urls = set()
    unique_events = []
    for event in all_events:
        if event["source_url"] not in seen_urls:
            seen_urls.add(event["source_url"])
            unique_events.append(event)

    return sorted(unique_events, key=lambda x: x.get("event_date", ""), reverse=True)
