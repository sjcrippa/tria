"""Analysis API routes - deep analysis endpoints."""

from fastapi import APIRouter, HTTPException, Query

from app.data.economic import get_latest_values, TRACKED_SERIES
from app.data.news import fetch_rss_news, fetch_newsapi_headlines
from app.data.geopolitical import fetch_geopolitical_events, fetch_market_relevant_events
from app.data.social import fetch_subreddit_posts, fetch_symbol_mentions
from app.analysis.sentiment import basic_sentiment_score

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.get("/macro")
async def get_macro_overview():
    """Get overview of key macroeconomic indicators."""
    indicators = get_latest_values()
    return {
        "indicators": indicators,
        "tracked_series": TRACKED_SERIES,
    }


@router.get("/news")
async def get_news_feed(limit: int = Query(30, ge=1, le=100)):
    """Get latest financial news with basic sentiment."""
    news = fetch_rss_news(max_per_feed=limit // 4)

    # Add basic sentiment score to each article
    for article in news:
        article["sentiment_score"] = basic_sentiment_score(article.get("title", ""))

    return {"news": news[:limit]}


@router.get("/news/search")
async def search_news(q: str = Query(..., min_length=2)):
    """Search news via NewsAPI."""
    articles = await fetch_newsapi_headlines(query=q)
    for article in articles:
        article["sentiment_score"] = basic_sentiment_score(article.get("title", ""))
    return {"news": articles}


@router.get("/geopolitical")
async def get_geopolitical_overview():
    """Get latest geopolitical events affecting markets."""
    events = await fetch_market_relevant_events()
    return {"events": events}


@router.get("/geopolitical/search")
async def search_geopolitical(
    q: str = Query(..., min_length=2),
    timespan: str = Query("7d"),
):
    """Search GDELT for specific geopolitical events."""
    events = await fetch_geopolitical_events(query=q, timespan=timespan)
    return {"events": events}


@router.get("/social/{symbol}")
async def get_social_sentiment(symbol: str, limit: int = Query(20, ge=1, le=50)):
    """Get social media mentions and sentiment for a symbol."""
    mentions = fetch_symbol_mentions(symbol.upper(), limit=limit)

    # Add basic sentiment to each post
    for post in mentions:
        post["sentiment_score"] = basic_sentiment_score(post.get("title", ""))

    avg_sentiment = 0.0
    if mentions:
        scores = [m["sentiment_score"] for m in mentions]
        avg_sentiment = round(sum(scores) / len(scores), 3)

    return {
        "symbol": symbol.upper(),
        "mentions": mentions,
        "total": len(mentions),
        "avg_sentiment": avg_sentiment,
    }


@router.get("/social/trending")
async def get_trending_posts(
    subreddit: str = Query("wallstreetbets"),
    sort: str = Query("hot"),
    limit: int = Query(20, ge=1, le=50),
):
    """Get trending posts from financial subreddits."""
    posts = fetch_subreddit_posts(subreddit, sort=sort, limit=limit)
    return {"subreddit": subreddit, "posts": posts}
