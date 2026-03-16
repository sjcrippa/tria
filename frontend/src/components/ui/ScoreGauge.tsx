"use client";

import { cn, scoreToLabel } from "@/lib/utils";

interface ScoreGaugeProps {
  score: number;
  size?: "sm" | "md" | "lg";
  label?: string;
  showLabel?: boolean;
}

export function ScoreGauge({ score, size = "md", label, showLabel = true }: ScoreGaugeProps) {
  const clampedScore = Math.max(-1, Math.min(1, score));

  // Map -1..+1 to 0..180 degrees for the arc
  const angle = ((clampedScore + 1) / 2) * 180;

  const dimensions = {
    sm: { width: 80, height: 48, strokeWidth: 4, fontSize: "text-xs" },
    md: { width: 120, height: 68, strokeWidth: 5, fontSize: "text-sm" },
    lg: { width: 180, height: 100, strokeWidth: 6, fontSize: "text-base" },
  }[size];

  const color =
    clampedScore > 0.3
      ? "var(--color-bull)"
      : clampedScore < -0.3
        ? "var(--color-bear)"
        : "var(--color-neutral)";

  const cx = dimensions.width / 2;
  const cy = dimensions.height - 4;
  const radius = cx - dimensions.strokeWidth - 4;

  // SVG arc path
  const startAngle = Math.PI;
  const endAngle = Math.PI - (angle * Math.PI) / 180;

  const startX = cx + radius * Math.cos(startAngle);
  const startY = cy + radius * Math.sin(startAngle);
  const endX = cx + radius * Math.cos(endAngle);
  const endY = cy + radius * Math.sin(endAngle);

  const largeArc = angle > 180 ? 1 : 0;
  const arcPath = `M ${startX} ${startY} A ${radius} ${radius} 0 ${largeArc} 1 ${endX} ${endY}`;

  // Background arc (full semicircle)
  const bgEndX = cx + radius * Math.cos(0);
  const bgEndY = cy + radius * Math.sin(0);
  const bgArcPath = `M ${startX} ${startY} A ${radius} ${radius} 0 1 1 ${bgEndX} ${bgEndY}`;

  return (
    <div className="flex flex-col items-center gap-1">
      {label && <span className="text-text-muted text-xs uppercase tracking-wider">{label}</span>}
      <svg width={dimensions.width} height={dimensions.height} className="overflow-visible">
        {/* Background track */}
        <path
          d={bgArcPath}
          fill="none"
          stroke="var(--color-border)"
          strokeWidth={dimensions.strokeWidth}
          strokeLinecap="round"
        />
        {/* Active arc */}
        <path
          d={arcPath}
          fill="none"
          stroke={color}
          strokeWidth={dimensions.strokeWidth}
          strokeLinecap="round"
          style={{
            filter: `drop-shadow(0 0 6px ${color}50)`,
            transition: "d 0.6s ease-out",
          }}
        />
        {/* Score text */}
        <text
          x={cx}
          y={cy - 8}
          textAnchor="middle"
          fill={color}
          className={cn("font-mono font-bold", dimensions.fontSize)}
        >
          {clampedScore >= 0 ? "+" : ""}
          {clampedScore.toFixed(2)}
        </text>
      </svg>
      {showLabel && (
        <span
          className={cn("font-mono text-xs font-semibold tracking-widest")}
          style={{ color }}
        >
          {scoreToLabel(clampedScore)}
        </span>
      )}
    </div>
  );
}
