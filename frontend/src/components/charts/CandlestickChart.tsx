"use client";

import { useEffect, useRef, useCallback } from "react";
import { createChart, type IChartApi, ColorType, CandlestickSeries, HistogramSeries } from "lightweight-charts";
import type { OHLCV } from "@/lib/api";

interface CandlestickChartProps {
  data: OHLCV[];
  height?: number;
}

export function CandlestickChart({ data, height = 400 }: CandlestickChartProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);

  const initChart = useCallback(() => {
    if (!containerRef.current) return;

    if (chartRef.current) {
      chartRef.current.remove();
      chartRef.current = null;
    }

    const chart = createChart(containerRef.current, {
      width: containerRef.current.clientWidth,
      height,
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#8892a4",
        fontFamily: "'JetBrains Mono', monospace",
        fontSize: 11,
      },
      grid: {
        vertLines: { color: "#1a1f2808" },
        horzLines: { color: "#2a304040" },
      },
      crosshair: {
        vertLine: { color: "#6366f150", width: 1, style: 2 },
        horzLine: { color: "#6366f150", width: 1, style: 2 },
      },
      rightPriceScale: {
        borderColor: "#2a3040",
        scaleMargins: { top: 0.1, bottom: 0.1 },
      },
      timeScale: {
        borderColor: "#2a3040",
        timeVisible: true,
        secondsVisible: false,
      },
    });

    const candlestickSeries = chart.addSeries(CandlestickSeries, {
      upColor: "#00dc82",
      downColor: "#ef4444",
      borderUpColor: "#00dc82",
      borderDownColor: "#ef4444",
      wickUpColor: "#00dc8280",
      wickDownColor: "#ef444480",
    });

    const volumeSeries = chart.addSeries(HistogramSeries, {
      priceFormat: { type: "volume" },
      priceScaleId: "volume",
    });

    chart.priceScale("volume").applyOptions({
      scaleMargins: { top: 0.85, bottom: 0 },
    });

    chartRef.current = chart;

    if (data.length > 0) {
      const candleData = data.map((d) => ({
        time: d.timestamp.split("T")[0].split(" ")[0] as string,
        open: d.open,
        high: d.high,
        low: d.low,
        close: d.close,
      }));

      const volumeData = data.map((d) => ({
        time: d.timestamp.split("T")[0].split(" ")[0] as string,
        value: d.volume,
        color: d.close >= d.open ? "#00dc8215" : "#ef444415",
      }));

      candlestickSeries.setData(candleData);
      volumeSeries.setData(volumeData);
      chart.timeScale().fitContent();
    }

    const handleResize = () => {
      if (containerRef.current && chartRef.current) {
        chartRef.current.applyOptions({
          width: containerRef.current.clientWidth,
        });
      }
    };

    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, [data, height]);

  useEffect(() => {
    const cleanup = initChart();
    return () => {
      cleanup?.();
      if (chartRef.current) {
        chartRef.current.remove();
        chartRef.current = null;
      }
    };
  }, [initChart]);

  return (
    <div className="relative">
      <div ref={containerRef} className="w-full" />
      {data.length === 0 && (
        <div className="absolute inset-0 flex items-center justify-center text-text-muted font-mono text-sm">
          No chart data available
        </div>
      )}
    </div>
  );
}
