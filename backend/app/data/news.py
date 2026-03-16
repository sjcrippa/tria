"""News data ingestion from RSS feeds and NewsAPI."""

import feedparser
import httpx
from datetime import datetime
from app.config import settings

RSS_FEEDS = {
    "yahoo_finance": "https://finance.yahoo.com/news/rssindex",
    "marketwatch": "http://feeds.marketwatch.com/marketwatch/topstories/",
    "cnbc": "https://www.cnbc.com/id/100003114/device/rss/rss.html",
    "investing": "https://www.investing.com/rss/news.rss",
}


def fetch_rss_news(max_per_feed: int = 10) -> list[dict]:
    """Fetch latest news from financial RSS feeds."""
    all_articles = []

    for source, url in RSS_FEEDS.items():
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:max_per_feed]:
                all_articles.append(
                    {
                        "source": source,
                        "title": entry.get("title", ""),
                        "url": entry.get("link", ""),
                        "summary": entry.get("summary", ""),
                        "published_at": _parse_date(
                            entry.get("published") or entry.get("updated")
                        ),
                    }
                )
        except Exception as e:
            print(f"RSS fetch failed for {source}: {e}")

    return sorted(
        all_articles,
        key=lambda x: x.get("published_at") or "",
        reverse=True,
    )


async def fetch_newsapi_headlines(
    query: str = "stock market OR economy OR trading",
    page_size: int = 20,
) -> list[dict]:
    """Fetch headlines from NewsAPI (100 req/day free)."""
    if not settings.NEWS_API_KEY:
        return []

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "sortBy": "publishedAt",
        "pageSize": page_size,
        "apiKey": settings.NEWS_API_KEY,
        "language": "en",
    }

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    return [
        {
            "source": article.get("source", {}).get("name", ""),
            "title": article.get("title", ""),
            "url": article.get("url", ""),
            "summary": article.get("description", ""),
            "published_at": article.get("publishedAt", ""),
        }
        for article in data.get("articles", [])
    ]


def _parse_date(date_str: str | None) -> str | None:
    """Try to parse various date formats to ISO."""
    if not date_str:
        return None
    try:
        from email.utils import parsedate_to_datetime

        dt = parsedate_to_datetime(date_str)
        return dt.isoformat()
    except Exception:
        return date_str
