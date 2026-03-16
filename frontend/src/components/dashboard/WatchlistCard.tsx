"use client";

import Link from "next/link";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { cn, formatPrice, formatPercent, scoreToLabel } from "@/lib/utils";
import type { SignalSummary } from "@/lib/api";

interface WatchlistCardProps {
  signal: SignalSummary;
  index: number;
}

export function WatchlistCard({ signal, index }: WatchlistCardProps) {
  const isPositive = signal.change_percent >= 0;
  const scoreVariant = signal.technical_score > 0.3 ? "bull" : signal.technical_score < -0.3 ? "bear" : "neutral";

  return (
    <Link href={`/market/${signal.symbol}`}>
      <Card hover className={cn("animate-fade-in-up", `stagger-${index + 1}`)}>
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-2">
              <span className="font-mono text-sm font-bold text-text-primary">
                {signal.symbol}
              </span>
              <Badge variant={scoreVariant}>
                {scoreToLabel(signal.technical_score)}
              </Badge>
            </div>
            <p className="mt-1 font-mono text-lg font-semibold text-text-primary">
              {formatPrice(signal.price)}
            </p>
          </div>

          <div className="text-right">
            <span
              className={cn(
                "font-mono text-sm font-semibold",
                isPositive ? "text-bull" : "text-bear"
              )}
            >
              {formatPercent(signal.change_percent)}
            </span>

            {/* Mini score bar */}
            <div className="mt-2 flex items-center gap-1">
              <div className="h-1 w-16 overflow-hidden rounded-full bg-bg-hover">
                <div
                  className={cn(
                    "h-full rounded-full transition-all duration-500",
                    signal.technical_score > 0.3
                      ? "bg-bull"
                      : signal.technical_score < -0.3
                        ? "bg-bear"
                        : "bg-neutral"
                  )}
                  style={{
                    width: `${((signal.technical_score + 1) / 2) * 100}%`,
                  }}
                />
              </div>
              <span className="font-mono text-[10px] text-text-muted">
                {signal.technical_score > 0 ? "+" : ""}
                {signal.technical_score.toFixed(2)}
              </span>
            </div>
          </div>
        </div>
      </Card>
    </Link>
  );
}
