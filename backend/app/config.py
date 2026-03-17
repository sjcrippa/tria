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
    # LLM Provider: "ollama" (free local), "groq" (free cloud), "anthropic" (paid)
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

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

    # Agent models (env-configurable for provider switching)
    AGENT_MODEL_ANALYST: str = os.getenv("AGENT_MODEL_ANALYST", "claude-sonnet-4-6")
    AGENT_MODEL_SYNTHESIZER: str = os.getenv("AGENT_MODEL_SYNTHESIZER", "claude-opus-4-6")

    # Agent max tokens
    AGENT_MAX_TOKENS_ANALYST: int = 4096
    AGENT_MAX_TOKENS_SYNTHESIZER: int = 16000


settings = Settings()
