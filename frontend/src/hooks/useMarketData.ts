"use client";

import { useState, useEffect, useCallback } from "react";
import { api, type SignalSummary, type OHLCV, type TechnicalScore, type AssetInfo } from "@/lib/api";

export function useSignals(symbols: string) {
  const [data, setData] = useState<SignalSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetch = useCallback(async () => {
    try {
      setLoading(true);
      const res = await api.signals.list(symbols);
      setData(res.signals);
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to fetch signals");
    } finally {
      setLoading(false);
    }
  }, [symbols]);

  useEffect(() => {
    fetch();
    const interval = setInterval(fetch, 60_000); // Refresh every 60s
    return () => clearInterval(interval);
  }, [fetch]);

  return { data, loading, error, refetch: fetch };
}

export function useAsset(symbol: string) {
  const [info, setInfo] = useState<AssetInfo | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!symbol) return;
    setLoading(true);
    api.market
      .get(symbol)
      .then((res) => {
        setInfo(res.info);
        setError(null);
      })
      .catch((e) => setError(e instanceof Error ? e.message : "Failed"))
      .finally(() => setLoading(false));
  }, [symbol]);

  return { info, loading, error };
}

export function useOHLCV(symbol: string, period = "3mo", interval = "1d") {
  const [data, setData] = useState<OHLCV[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!symbol) return;
    setLoading(true);
    api.market
      .history(symbol, period, interval)
      .then((res) => setData(res.data))
      .catch(() => setData([]))
      .finally(() => setLoading(false));
  }, [symbol, period, interval]);

  return { data, loading };
}

export function useTechnicalAnalysis(symbol: string) {
  const [score, setScore] = useState<TechnicalScore | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!symbol) return;
    setLoading(true);
    api.market
      .analysis(symbol)
      .then((res) => setScore(res.technical_score))
      .catch(() => setScore(null))
      .finally(() => setLoading(false));
  }, [symbol]);

  return { score, loading };
}
