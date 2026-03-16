export function cn(...classes: (string | false | null | undefined)[]): string {
  return classes.filter(Boolean).join(" ");
}

export function formatPrice(price: number, currency = "USD"): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: price < 1 ? 6 : 2,
  }).format(price);
}

export function formatPercent(value: number): string {
  const sign = value >= 0 ? "+" : "";
  return `${sign}${value.toFixed(2)}%`;
}

export function formatLargeNumber(num: number | null): string {
  if (num === null) return "—";
  if (num >= 1_000_000_000_000) return `${(num / 1_000_000_000_000).toFixed(1)}T`;
  if (num >= 1_000_000_000) return `${(num / 1_000_000_000).toFixed(1)}B`;
  if (num >= 1_000_000) return `${(num / 1_000_000).toFixed(1)}M`;
  if (num >= 1_000) return `${(num / 1_000).toFixed(1)}K`;
  return num.toFixed(2);
}

export function scoreToColor(score: number): string {
  if (score > 0.3) return "text-bull";
  if (score < -0.3) return "text-bear";
  return "text-neutral";
}

export function scoreToBgColor(score: number): string {
  if (score > 0.3) return "bg-bull-dim";
  if (score < -0.3) return "bg-bear-dim";
  return "bg-neutral-dim";
}

export function scoreToLabel(score: number): string {
  if (score > 0.6) return "STRONG BUY";
  if (score > 0.3) return "BUY";
  if (score > -0.3) return "HOLD";
  if (score > -0.6) return "SELL";
  return "STRONG SELL";
}

export function timeAgo(dateStr: string | null): string {
  if (!dateStr) return "";
  const date = new Date(dateStr);
  const now = new Date();
  const seconds = Math.floor((now.getTime() - date.getTime()) / 1000);

  if (seconds < 60) return "just now";
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
  return `${Math.floor(seconds / 86400)}d ago`;
}
