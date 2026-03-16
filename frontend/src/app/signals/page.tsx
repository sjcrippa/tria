"use client";

import { useState, useEffect } from "react";
import { api, type DetailedSignal } from "@/lib/api";
import { SignalCard } from "@/components/signals/SignalCard";
import { Card, CardHeader, CardTitle } from "@/components/ui/Card";

const SYMBOLS = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "BTC-USD", "ETH-USD"];

export default function SignalsPage() {
  const [signals, setSignals] = useState<DetailedSignal[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchSignals() {
      const results: DetailedSignal[] = [];
      for (const symbol of SYMBOLS) {
        try {
          const signal = await api.signals.get(symbol);
          results.push(signal);
        } catch {
          // Skip failed symbols
        }
      }
      setSignals(results);
      setLoading(false);
    }
    fetchSignals();
  }, []);

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="font-mono text-xl font-bold tracking-tight text-text-primary">
          Trading Signals
        </h1>
        <p className="mt-1 text-sm text-text-muted">
          Composite analysis combining technical, fundamental, sentiment, and geopolitical signals
        </p>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="animate-pulse rounded-lg border border-border bg-bg-secondary p-6">
              <div className="h-4 w-24 rounded bg-bg-hover" />
              <div className="mt-4 h-20 rounded bg-bg-hover" />
            </div>
          ))}
        </div>
      ) : (
        <>
          {/* Summary stats */}
          <div className="grid grid-cols-3 gap-4">
            <Card>
              <div className="text-center">
                <span className="text-[10px] font-mono uppercase text-text-muted">Buy Signals</span>
                <p className="mt-1 font-mono text-2xl font-bold text-bull">
                  {signals.filter((s) => s.signal.direction === "buy").length}
                </p>
              </div>
            </Card>
            <Card>
              <div className="text-center">
                <span className="text-[10px] font-mono uppercase text-text-muted">Hold Signals</span>
                <p className="mt-1 font-mono text-2xl font-bold text-neutral">
                  {signals.filter((s) => s.signal.direction === "hold").length}
                </p>
              </div>
            </Card>
            <Card>
              <div className="text-center">
                <span className="text-[10px] font-mono uppercase text-text-muted">Sell Signals</span>
                <p className="mt-1 font-mono text-2xl font-bold text-bear">
                  {signals.filter((s) => s.signal.direction === "sell").length}
                </p>
              </div>
            </Card>
          </div>

          {/* Signal cards */}
          <Card>
            <CardHeader>
              <CardTitle>Active Signals</CardTitle>
              <span className="font-mono text-[10px] text-text-muted">
                {signals.length} assets analyzed
              </span>
            </CardHeader>
            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              {signals.map((signal) => (
                <SignalCard key={signal.symbol} signal={signal} />
              ))}
            </div>
          </Card>

          {/* Disclaimer */}
          <p className="text-center text-[10px] font-mono text-text-muted/60 uppercase tracking-wider">
            This is not financial advice. Past performance does not guarantee future results.
          </p>
        </>
      )}
    </div>
  );
}
