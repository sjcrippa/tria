"""Social media sentiment from Reddit."""

import praw
from app.config import settings

FINANCIAL_SUBREDDITS = [
    "wallstreetbets",
    "stocks",
    "investing",
    "cryptocurrency",
    "options",
    "forex",
]


def get_reddit_client() -> praw.Reddit | None:
    """Create Reddit client if credentials available."""
    if not settings.REDDIT_CLIENT_ID or not settings.REDDIT_CLIENT_SECRET:
        return None

    return praw.Reddit(
        client_id=settings.REDDIT_CLIENT_ID,
        client_secret=settings.REDDIT_CLIENT_SECRET,
        user_agent=settings.REDDIT_USER_AGENT,
    )


def fetch_subreddit_posts(
    subreddit_name: str = "wallstreetbets",
    sort: str = "hot",
    limit: int = 20,
) -> list[dict]:
    """Fetch posts from a financial subreddit."""
    reddit = get_reddit_client()
    if not reddit:
        return []

    subreddit = reddit.subreddit(subreddit_name)

    if sort == "hot":
        posts = subreddit.hot(limit=limit)
    elif sort == "new":
        posts = subreddit.new(limit=limit)
    elif sort == "top":
        posts = subreddit.top(limit=limit, time_filter="day")
    else:
        posts = subreddit.hot(limit=limit)

    results = []
    for post in posts:
        if post.stickied:
            continue
        results.append(
            {
                "subreddit": subreddit_name,
                "title": post.title,
                "text": post.selftext[:500] if post.selftext else "",
                "score": post.score,
                "upvote_ratio": post.upvote_ratio,
                "num_comments": post.num_comments,
                "url": f"https://reddit.com{post.permalink}",
                "created_at": post.created_utc,
            }
        )

    return results


def fetch_symbol_mentions(
    symbol: str,
    subreddits: list[str] | None = None,
    limit: int = 10,
) -> list[dict]:
    """Search for mentions of a specific symbol across subreddits."""
    reddit = get_reddit_client()
    if not reddit:
        return []

    if subreddits is None:
        subreddits = FINANCIAL_SUBREDDITS

    results = []
    for sub_name in subreddits:
        try:
            subreddit = reddit.subreddit(sub_name)
            for post in subreddit.search(symbol, sort="new", limit=limit):
                results.append(
                    {
                        "subreddit": sub_name,
                        "title": post.title,
                        "text": post.selftext[:300] if post.selftext else "",
                        "score": post.score,
                        "num_comments": post.num_comments,
                        "created_at": post.created_utc,
                    }
                )
        except Exception:
            continue

    return sorted(results, key=lambda x: x.get("created_at", 0), reverse=True)
