"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/", label: "Dashboard", icon: "◈" },
  { href: "/signals", label: "Signals", icon: "◆" },
  { href: "/analysis", label: "Analysis", icon: "◇" },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed left-0 top-0 z-40 flex h-screen w-16 flex-col items-center border-r border-border bg-bg-secondary py-6 lg:w-56">
      {/* Logo */}
      <Link href="/" className="mb-8 flex items-center gap-3 px-4">
        <div className="relative flex h-9 w-9 items-center justify-center">
          <div className="absolute inset-0 rounded-lg bg-accent/20" />
          <span className="relative font-mono text-lg font-bold text-accent">T</span>
        </div>
        <span className="hidden font-mono text-sm font-semibold tracking-widest text-text-primary lg:block">
          TRIA
        </span>
      </Link>

      {/* Navigation */}
      <nav className="flex flex-1 flex-col gap-1 w-full px-2">
        {navItems.map((item) => {
          const isActive =
            item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);

          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-md px-3 py-2.5 text-sm transition-all",
                isActive
                  ? "bg-accent/10 text-accent border border-accent/20"
                  : "text-text-secondary hover:bg-bg-hover hover:text-text-primary border border-transparent"
              )}
            >
              <span className="text-base">{item.icon}</span>
              <span className="hidden lg:block font-medium">{item.label}</span>
            </Link>
          );
        })}
      </nav>

      {/* Status indicator */}
      <div className="px-4 pb-2">
        <div className="flex items-center gap-2">
          <div className="h-1.5 w-1.5 rounded-full bg-bull animate-pulse" />
          <span className="hidden text-[10px] font-mono text-text-muted uppercase tracking-wider lg:block">
            Live
          </span>
        </div>
      </div>
    </aside>
  );
}
