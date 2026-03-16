const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  });

  if (!res.ok) {
    throw new Error(`API Error: ${res.status} ${res.statusText}`);
  }

  return res.json();
}

// Market endpoints
export const api = {
  health: () => fetchAPI<{ status: string }>("/api/health"),

  market: {
    search: (q: string) =>
      fetchAPI<{ results: AssetSearchResult[] }>(`/api/market/search?q=${encodeURIComponent(q)}`),

    get: (symbol: string) =>
      fetchAPI<{ info: AssetInfo; quote: Quote | null }>(`/api/market/${symbol}`),

    history: (symbol: string, period = "3mo", interval = "1d") =>
      fetchAPI<{ symbol: string; data: OHLCV[] }>(
        `/api/market/${symbol}/history?period=${period}&interval=${interval}`
      ),

    analysis: (symbol: string, period = "6mo") =>
      fetchAPI<{ symbol: string; technical_score: TechnicalScore; recent_data: Record<string, unknown>[] }>(
        `/api/market/${symbol}/analysis?period=${period}`
      ),

    news: (symbol: string, days = 7) =>
      fetchAPI<{ symbol: string; news: NewsItem[] }>(`/api/market/${symbol}/news?days=${days}`),
  },

  signals: {
    list: (symbols = "AAPL,MSFT,GOOGL,BTC-USD,ETH-USD") =>
      fetchAPI<{ signals: SignalSummary[] }>(`/api/signals?symbols=${symbols}`),

    get: (symbol: string) => fetchAPI<DetailedSignal>(`/api/signals/${symbol}`),
  },

  analysis: {
    macro: () => fetchAPI<{ indicators: MacroIndicator[]; tracked_series: Record<string, string> }>("/api/analysis/macro"),
    news: (limit = 30) => fetchAPI<{ news: NewsWithSentiment[] }>(`/api/analysis/news?limit=${limit}`),
    geopolitical: () => fetchAPI<{ events: GeoEvent[] }>("/api/analysis/geopolitical"),
    social: (symbol: string) =>
      fetchAPI<{ symbol: string; mentions: SocialMention[]; avg_sentiment: number }>(
        `/api/analysis/social/${symbol}`
      ),
  },
};

// Types
export interface AssetSearchResult {
  symbol: string;
  name: string;
  type: string;
}

export interface AssetInfo {
  symbol: string;
  name: string;
  asset_type: string;
  exchange: string;
  currency: string;
  current_price: number | null;
  market_cap: number | null;
  sector: string | null;
}

export interface Quote {
  current_price: number;
  change: number;
  change_percent: number;
  high: number;
  low: number;
  open: number;
  previous_close: number;
  timestamp: string;
}

export interface OHLCV {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface TechnicalScore {
  score: number;
  signals: Record<string, { value?: number; signal: string; score: number }>;
  summary: string;
  indicators_count: number;
}

export interface SignalSummary {
  symbol: string;
  price: number;
  change_percent: number;
  technical_score: number;
  summary: string;
}

export interface DetailedSignal {
  symbol: string;
  signal: { direction: string; strength: string; composite_score: number };
  scores: Record<string, { score: number; weight: number; detail: unknown }>;
  trade_suggestion: {
    entry_price: number;
    stop_loss: number;
    take_profit: number;
    risk_reward_ratio: number;
    note: string;
  };
  disclaimer: string;
}

export interface NewsItem {
  source: string;
  title: string;
  url: string;
  summary: string;
  published_at: string | null;
}

export interface NewsWithSentiment extends NewsItem {
  sentiment_score: number;
}

export interface MacroIndicator {
  series_id: string;
  name: string;
  value: number;
  timestamp: string;
}

export interface GeoEvent {
  title: string;
  source_url: string;
  source: string;
  countries: string;
  tone: number;
  event_date: string;
}

export interface SocialMention {
  subreddit: string;
  title: string;
  text: string;
  score: number;
  num_comments: number;
  sentiment_score: number;
  created_at: number;
}
