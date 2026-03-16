"use client";

import { use, useState } from "react";
import { useAsset, useOHLCV, useTechnicalAnalysis } from "@/hooks/useMarketData";
import { CandlestickChart } from "@/components/charts/CandlestickChart";
import { ScoreGauge } from "@/components/ui/ScoreGauge";
import { Card, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { cn, formatPrice, formatLargeNumber } from "@/lib/utils";

export default function MarketDetailPage({
  params,
}: {
  params: Promise<{ symbol: string }>;
}) {
  const { symbol } = use(params);
  const upperSymbol = symbol.toUpperCase();

  const [period, setPeriod] = useState("3mo");
  const { info, loading: infoLoading } = useAsset(upperSymbol);
  const { data: ohlcv, loading: chartLoading } = useOHLCV(upperSymbol, period);
  const { score, loading: scoreLoading } = useTechnicalAnalysis(upperSymbol);

  const periods = ["1mo", "3mo", "6mo", "1y", "2y"];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-end justify-between">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="font-mono text-2xl font-bold text-text-primary">
              {upperSymbol}
            </h1>
            {info && (
              <Badge variant="accent">{info.asset_type.toUpperCase()}</Badge>
            )}
          </div>
          {info && (
            <p className="mt-1 text-sm text-text-secondary">{info.name}</p>
          )}
        </div>

        {info?.current_price && (
          <div className="text-right">
            <p className="font-mono text-3xl font-bold text-text-primary">
              {formatPrice(info.current_price)}
            </p>
            {info.sector && (
              <p className="text-xs text-text-muted">{info.sector}</p>
            )}
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-4">
        {/* Chart - spans 3 columns */}
        <div className="xl:col-span-3 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Price Chart</CardTitle>
              <div className="flex gap-1">
                {periods.map((p) => (
                  <button
                    key={p}
                    onClick={() => setPeriod(p)}
                    className={cn(
                      "rounded px-2.5 py-1 font-mono text-[10px] uppercase tracking-wider transition-colors",
                      period === p
                        ? "bg-accent/20 text-accent"
                        : "text-text-muted hover:text-text-secondary hover:bg-bg-hover"
                    )}
                  >
                    {p}
                  </button>
                ))}
              </div>
            </CardHeader>

            {chartLoading ? (
              <div className="flex h-[400px] items-center justify-center">
                <span className="font-mono text-sm text-text-muted animate-pulse">
                  Loading chart data...
                </span>
              </div>
            ) : (
              <CandlestickChart data={ohlcv} height={400} />
            )}
          </Card>

          {/* Technical indicators breakdown */}
          {score && (
            <Card>
              <CardHeader>
                <CardTitle>Technical Indicators</CardTitle>
                <span className="font-mono text-[10px] text-text-muted">
                  {score.indicators_count} indicators analyzed
                </span>
              </CardHeader>

              <div className="grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-5">
                {Object.entries(score.signals).map(([name, data]) => {
                  const variant =
                    data.score > 0.1 ? "bull" : data.score < -0.1 ? "bear" : "neutral";
                  return (
                    <div
                      key={name}
                      className="rounded-md border border-border bg-bg-tertiary p-3"
                    >
                      <span className="text-[10px] font-mono uppercase tracking-wider text-text-muted">
                        {name.replace("_", " ")}
                      </span>
                      <div className="mt-1 flex items-center justify-between">
                        <Badge variant={variant}>{data.signal}</Badge>
                        <span
                          className={cn(
                            "font-mono text-xs font-bold",
                            data.score > 0 ? "text-bull" : data.score < 0 ? "text-bear" : "text-text-muted"
                          )}
                        >
                          {data.score > 0 ? "+" : ""}
                          {data.score.toFixed(2)}
                        </span>
                      </div>
                      {data.value !== undefined && (
                        <p className="mt-1 font-mono text-xs text-text-secondary">
                          {typeof data.value === "number" ? data.value.toFixed(2) : data.value}
                        </p>
                      )}
                    </div>
                  );
                })}
              </div>
            </Card>
          )}
        </div>

        {/* Right sidebar - Score + Info */}
        <div className="space-y-6">
          {/* Technical Score Gauge */}
          <Card>
            <CardHeader>
              <CardTitle>Technical Score</CardTitle>
            </CardHeader>
            <div className="flex justify-center py-2">
              {scoreLoading ? (
                <div className="h-24 w-32 animate-pulse rounded bg-bg-hover" />
              ) : score ? (
                <ScoreGauge score={score.score} size="lg" />
              ) : (
                <span className="text-sm text-text-muted">No data</span>
              )}
            </div>
            {score && (
              <p className="mt-2 text-center text-xs text-text-secondary">
                {score.summary}
              </p>
            )}
          </Card>

          {/* Asset info */}
          {info && (
            <Card>
              <CardHeader>
                <CardTitle>Asset Info</CardTitle>
              </CardHeader>
              <div className="space-y-2.5">
                {[
                  ["Type", info.asset_type.toUpperCase()],
                  ["Exchange", info.exchange],
                  ["Currency", info.currency],
                  ["Market Cap", formatLargeNumber(info.market_cap)],
                  ["Sector", info.sector || "—"],
                ].map(([label, value]) => (
                  <div key={label} className="flex items-center justify-between">
                    <span className="text-xs text-text-muted">{label}</span>
                    <span className="font-mono text-xs text-text-primary">{value}</span>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
