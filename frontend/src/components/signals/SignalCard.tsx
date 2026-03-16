"use client";

import Link from "next/link";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { ScoreGauge } from "@/components/ui/ScoreGauge";
import { cn, formatPrice } from "@/lib/utils";
import type { DetailedSignal } from "@/lib/api";

interface SignalCardProps {
  signal: DetailedSignal;
}

export function SignalCard({ signal }: SignalCardProps) {
  const { direction, strength, composite_score } = signal.signal;
  const variant = direction === "buy" ? "bull" : direction === "sell" ? "bear" : "neutral";

  return (
    <Card className="relative overflow-hidden">
      {/* Top accent line */}
      <div
        className={cn(
          "absolute left-0 right-0 top-0 h-[2px]",
          direction === "buy" ? "bg-bull" : direction === "sell" ? "bg-bear" : "bg-neutral"
        )}
      />

      <div className="flex items-start justify-between pt-2">
        <div>
          <div className="flex items-center gap-2">
            <Link href={`/market/${signal.symbol}`} className="font-mono text-base font-bold text-text-primary hover:text-accent transition-colors">
              {signal.symbol}
            </Link>
            <Badge variant={variant}>
              {direction} · {strength}
            </Badge>
          </div>

          {/* Trade suggestion */}
          <div className="mt-3 grid grid-cols-3 gap-4">
            <div>
              <span className="text-[10px] font-mono uppercase text-text-muted">Entry</span>
              <p className="font-mono text-sm text-text-primary">
                {formatPrice(signal.trade_suggestion.entry_price)}
              </p>
            </div>
            <div>
              <span className="text-[10px] font-mono uppercase text-text-muted">Stop Loss</span>
              <p className="font-mono text-sm text-bear">
                {formatPrice(signal.trade_suggestion.stop_loss)}
              </p>
            </div>
            <div>
              <span className="text-[10px] font-mono uppercase text-text-muted">Take Profit</span>
              <p className="font-mono text-sm text-bull">
                {formatPrice(signal.trade_suggestion.take_profit)}
              </p>
            </div>
          </div>

          {/* Score breakdown */}
          <div className="mt-3 flex items-center gap-3">
            {Object.entries(signal.scores).map(([key, val]) => (
              <div key={key} className="flex items-center gap-1.5">
                <div
                  className={cn(
                    "h-1.5 w-1.5 rounded-full",
                    val.score > 0.1 ? "bg-bull" : val.score < -0.1 ? "bg-bear" : "bg-text-muted"
                  )}
                />
                <span className="text-[10px] font-mono text-text-muted capitalize">{key}</span>
                <span
                  className={cn(
                    "text-[10px] font-mono font-semibold",
                    val.score > 0.1 ? "text-bull" : val.score < -0.1 ? "text-bear" : "text-text-muted"
                  )}
                >
                  {val.score > 0 ? "+" : ""}
                  {val.score.toFixed(2)}
                </span>
              </div>
            ))}
          </div>
        </div>

        <ScoreGauge score={composite_score} size="sm" showLabel={false} />
      </div>
    </Card>
  );
}
