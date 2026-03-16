import { cn } from "@/lib/utils";

interface BadgeProps {
  children: React.ReactNode;
  variant: "bull" | "bear" | "neutral" | "accent";
  className?: string;
}

const variants = {
  bull: "bg-bull-dim text-bull border-bull/20",
  bear: "bg-bear-dim text-bear border-bear/20",
  neutral: "bg-neutral-dim text-neutral border-neutral/20",
  accent: "bg-accent-dim text-accent border-accent/20",
};

export function Badge({ children, variant, className }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded border px-2 py-0.5 font-mono text-[10px] font-semibold uppercase tracking-wider",
        variants[variant],
        className
      )}
    >
      {children}
    </span>
  );
}
