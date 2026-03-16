import sqlite3
import aiosqlite
from app.config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT UNIQUE NOT NULL,
    name TEXT,
    asset_type TEXT NOT NULL DEFAULT 'stock',  -- stock, crypto, forex, etf
    exchange TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ohlcv (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    open REAL NOT NULL,
    high REAL NOT NULL,
    low REAL NOT NULL,
    close REAL NOT NULL,
    volume REAL,
    FOREIGN KEY (asset_id) REFERENCES assets(id),
    UNIQUE(asset_id, timestamp)
);

CREATE TABLE IF NOT EXISTS indicators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    name TEXT NOT NULL,
    value REAL,
    FOREIGN KEY (asset_id) REFERENCES assets(id)
);

CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    direction TEXT NOT NULL,          -- buy, sell, hold
    strength REAL NOT NULL,           -- -1.0 to +1.0
    technical_score REAL,
    sentiment_score REAL,
    fundamental_score REAL,
    geopolitical_score REAL,
    reasoning TEXT,                   -- LLM-generated explanation
    FOREIGN KEY (asset_id) REFERENCES assets(id)
);

CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT,
    title TEXT NOT NULL,
    url TEXT,
    summary TEXT,
    sentiment_score REAL,
    related_assets TEXT,              -- JSON array of symbols
    published_at TIMESTAMP,
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS economic_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    series_id TEXT NOT NULL,
    name TEXT,
    value REAL,
    timestamp TIMESTAMP NOT NULL,
    source TEXT DEFAULT 'FRED',
    UNIQUE(series_id, timestamp)
);

CREATE TABLE IF NOT EXISTS geopolitical_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT,
    title TEXT,
    countries TEXT,                   -- JSON array
    tone REAL,                        -- GDELT tone score
    source_url TEXT,
    event_date TIMESTAMP,
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL,
    trade_type TEXT NOT NULL,         -- paper, live
    direction TEXT NOT NULL,          -- long, short
    entry_price REAL NOT NULL,
    exit_price REAL,
    quantity REAL NOT NULL,
    stop_loss REAL,
    take_profit REAL,
    pnl REAL,
    status TEXT DEFAULT 'open',       -- open, closed, cancelled
    opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP,
    signal_id INTEGER,
    FOREIGN KEY (asset_id) REFERENCES assets(id),
    FOREIGN KEY (signal_id) REFERENCES signals(id)
);

CREATE INDEX IF NOT EXISTS idx_ohlcv_asset_time ON ohlcv(asset_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_signals_asset_time ON signals(asset_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_news_published ON news(published_at);
CREATE INDEX IF NOT EXISTS idx_economic_series ON economic_data(series_id, timestamp);
"""


def init_db():
    """Initialize database with schema (sync, for startup)."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.executescript(SCHEMA)
    conn.close()


async def get_db() -> aiosqlite.Connection:
    """Get async database connection."""
    db = await aiosqlite.connect(str(DB_PATH))
    db.row_factory = aiosqlite.Row
    return db
