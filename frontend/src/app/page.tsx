"use client";

import { useSignals } from "@/hooks/useMarketData";
import { WatchlistCard } from "@/components/dashboard/WatchlistCard";
import { NewsFeed } from "@/components/dashboard/NewsFeed";
import { ScoreGauge } from "@/components/ui/ScoreGauge";
import { Card, CardHeader, CardTitle } from "@/components/ui/Card";

const DEFAULT_WATCHLIST = "AAPL,MSFT,GOOGL,AMZN,BTC-USD,ETH-USD,TSLA,NVDA";

export default function DashboardPage() {
  const { data: signals, loading } = useSignals(DEFAULT_WATCHLIST);

  const avgScore =
    signals.length > 0
      ? signals.reduce((sum, s) => sum + s.technical_score, 0) / signals.length
      : 0;

  return (
    <div className="flex h-screen">
      <div className="flex-1 overflow-y-auto p-6">
        {/* Header */}
        <div className="mb-6 flex items-end justify-between">
          <div>
            <h1 className="font-mono text-xl font-bold tracking-tight text-text-primary">
              Dashboard
            </h1>
            <p className="mt-1 text-sm text-text-muted">
              Real-time market overview and trading signals
            </p>
          </div>
          <ScoreGauge score={avgScore} size="sm" label="Market Mood" />
        </div>

        {/* Watchlist */}
        <Card className="mb-6">
          <CardHeader>
            <CardTitle>Watchlist</CardTitle>
            <span className="font-mono text-[10px] text-text-muted">
              {signals.length} assets tracked
            </span>
          </CardHeader>

          {loading ? (
            <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4">
              {Array.from({ length: 8 }).map((_, i) => (
                <div key={i} className="animate-pulse rounded-lg bg-bg-hover p-4">
                  <div className="h-4 w-20 rounded bg-bg-tertiary" />
                  <div className="mt-3 h-6 w-24 rounded bg-bg-tertiary" />
                </div>
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4">
              {signals.map((signal, i) => (
                <WatchlistCard key={signal.symbol} signal={signal} index={i} />
              ))}
            </div>
          )}
        </Card>

        {/* Signal table */}
        <Card>
          <CardHeader>
            <CardTitle>Signal Overview</CardTitle>
          </CardHeader>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left">
                  {["Symbol", "Price", "Change", "Score", "Signal"].map((h) => (
                    <th key={h} className="pb-2 font-mono text-[10px] font-medium uppercase tracking-wider text-text-muted">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-border/50">
                {signals.map((s) => (
                  <tr key={s.symbol} className="hover:bg-bg-hover/50 transition-colors">
                    <td className="py-2.5 font-mono font-semibold text-text-primary">
                      <a href={`/market/${s.symbol}`} className="hover:text-accent transition-colors">
                        {s.symbol}
                      </a>
                    </td>
                    <td className="py-2.5 font-mono text-text-secondary">
                      ${s.price.toFixed(2)}
                    </td>
                    <td className={`py-2.5 font-mono font-medium ${s.change_percent >= 0 ? "text-bull" : "text-bear"}`}>
                      {s.change_percent >= 0 ? "+" : ""}{s.change_percent.toFixed(2)}%
                    </td>
                    <td className="py-2.5">
                      <div className="flex items-center gap-2">
                        <div className="h-1 w-12 overflow-hidden rounded-full bg-bg-hover">
                          <div
                            className={`h-full rounded-full ${s.technical_score > 0.3 ? "bg-bull" : s.technical_score < -0.3 ? "bg-bear" : "bg-neutral"}`}
                            style={{ width: `${((s.technical_score + 1) / 2) * 100}%` }}
                          />
                        </div>
                        <span className="font-mono text-xs text-text-muted">
                          {s.technical_score > 0 ? "+" : ""}{s.technical_score.toFixed(2)}
                        </span>
                      </div>
                    </td>
                    <td className="py-2.5 font-mono text-xs text-text-secondary">{s.summary}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </div>

      {/* News sidebar */}
      <div className="hidden w-80 shrink-0 border-l border-border p-4 xl:block">
        <NewsFeed />
      </div>
    </div>
  );
}
