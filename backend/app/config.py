from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "tria.db"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)


class Settings:
    # Claude API
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    # Market Data
    FINNHUB_API_KEY: str = os.getenv("FINNHUB_API_KEY", "")
    TWELVE_DATA_API_KEY: str = os.getenv("TWELVE_DATA_API_KEY", "")

    # News
    NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")

    # Social
    REDDIT_CLIENT_ID: str = os.getenv("REDDIT_CLIENT_ID", "")
    REDDIT_CLIENT_SECRET: str = os.getenv("REDDIT_CLIENT_SECRET", "")
    REDDIT_USER_AGENT: str = os.getenv("REDDIT_USER_AGENT", "tria-agent")

    # Economic
    FRED_API_KEY: str = os.getenv("FRED_API_KEY", "")

    # Alerts
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID: str = os.getenv("TELEGRAM_CHAT_ID", "")

    # Database
    DATABASE_URL: str = f"sqlite+aiosqlite:///{DB_PATH}"

    # Signal weights
    WEIGHT_TECHNICAL: float = 0.35
    WEIGHT_SENTIMENT: float = 0.25
    WEIGHT_FUNDAMENTAL: float = 0.25
    WEIGHT_GEOPOLITICAL: float = 0.15


settings = Settings()
