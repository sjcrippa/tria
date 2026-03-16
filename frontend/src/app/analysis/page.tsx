"use client";

import { useState, useEffect } from "react";
import { api, type MacroIndicator, type GeoEvent, type NewsWithSentiment } from "@/lib/api";
import { Card, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { cn, timeAgo } from "@/lib/utils";

export default function AnalysisPage() {
  const [macro, setMacro] = useState<MacroIndicator[]>([]);
  const [events, setEvents] = useState<GeoEvent[]>([]);
  const [news, setNews] = useState<NewsWithSentiment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.allSettled([
      api.analysis.macro().then((r) => setMacro(r.indicators)),
      api.analysis.geopolitical().then((r) => setEvents(r.events)),
      api.analysis.news(30).then((r) => setNews(r.news)),
    ]).finally(() => setLoading(false));
  }, []);

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="font-mono text-xl font-bold tracking-tight text-text-primary">
          Deep Analysis
        </h1>
        <p className="mt-1 text-sm text-text-muted">
          Macro economics, geopolitical events, and market sentiment
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        {/* Macro indicators */}
        <Card className="xl:col-span-1">
          <CardHeader>
            <CardTitle>Macro Indicators</CardTitle>
            <Badge variant="accent">FRED</Badge>
          </CardHeader>

          {loading ? (
            <div className="space-y-3">
              {Array.from({ length: 8 }).map((_, i) => (
                <div key={i} className="animate-pulse flex justify-between">
                  <div className="h-3 w-32 rounded bg-bg-hover" />
                  <div className="h-3 w-16 rounded bg-bg-hover" />
                </div>
              ))}
            </div>
          ) : macro.length > 0 ? (
            <div className="space-y-1">
              {macro.map((ind) => (
                <div
                  key={ind.series_id}
                  className="flex items-center justify-between rounded px-2 py-2 hover:bg-bg-hover/50 transition-colors"
                >
                  <div className="min-w-0 flex-1">
                    <p className="text-xs text-text-primary truncate">{ind.name}</p>
                    <p className="font-mono text-[10px] text-text-muted">{ind.series_id}</p>
                  </div>
                  <span className="font-mono text-sm font-semibold text-text-primary ml-3">
                    {typeof ind.value === "number" ? ind.value.toFixed(2) : ind.value}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-text-muted">
              Set FRED_API_KEY in .env to see macro data
            </p>
          )}
        </Card>

        {/* Geopolitical events */}
        <Card className="xl:col-span-1">
          <CardHeader>
            <CardTitle>Geopolitical Events</CardTitle>
            <Badge variant="accent">GDELT</Badge>
          </CardHeader>

          {loading ? (
            <div className="space-y-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} className="animate-pulse space-y-1.5">
                  <div className="h-3 w-full rounded bg-bg-hover" />
                  <div className="h-3 w-2/3 rounded bg-bg-hover" />
                </div>
              ))}
            </div>
          ) : (
            <div className="space-y-0 max-h-[600px] overflow-y-auto">
              {events.slice(0, 30).map((event, i) => (
                <a
                  key={`${event.source_url}-${i}`}
                  href={event.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="block border-b border-border/30 py-2.5 hover:bg-bg-hover/50 rounded px-1 transition-colors"
                >
                  <div className="flex items-start gap-2">
                    <div
                      className={cn(
                        "mt-1 h-1.5 w-1.5 shrink-0 rounded-full",
                        event.tone > 1 ? "bg-bull" : event.tone < -1 ? "bg-bear" : "bg-text-muted"
                      )}
                    />
                    <div className="min-w-0">
                      <p className="text-xs text-text-primary leading-relaxed line-clamp-2">
                        {event.title}
                      </p>
                      <div className="mt-1 flex items-center gap-2">
                        <span className="text-[10px] font-mono text-text-muted uppercase">
                          {event.source}
                        </span>
                        <span className="text-[10px] font-mono text-text-muted">
                          tone: {event.tone.toFixed(1)}
                        </span>
                      </div>
                    </div>
                  </div>
                </a>
              ))}
              {events.length === 0 && (
                <p className="text-sm text-text-muted py-4 text-center">
                  No geopolitical events loaded
                </p>
              )}
            </div>
          )}
        </Card>

        {/* News sentiment */}
        <Card className="xl:col-span-1">
          <CardHeader>
            <CardTitle>News Sentiment</CardTitle>
            <Badge variant="accent">RSS</Badge>
          </CardHeader>

          {loading ? (
            <div className="space-y-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} className="animate-pulse space-y-1.5">
                  <div className="h-3 w-full rounded bg-bg-hover" />
                  <div className="h-3 w-1/2 rounded bg-bg-hover" />
                </div>
              ))}
            </div>
          ) : (
            <div className="space-y-0 max-h-[600px] overflow-y-auto">
              {news.map((item, i) => (
                <a
                  key={`${item.url}-${i}`}
                  href={item.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="block border-b border-border/30 py-2.5 hover:bg-bg-hover/50 rounded px-1 transition-colors"
                >
                  <div className="flex items-start gap-2">
                    <div
                      className={cn(
                        "mt-1 h-1.5 w-1.5 shrink-0 rounded-full",
                        item.sentiment_score > 0.1
                          ? "bg-bull"
                          : item.sentiment_score < -0.1
                            ? "bg-bear"
                            : "bg-text-muted"
                      )}
                    />
                    <div className="min-w-0">
                      <p className="text-xs text-text-primary leading-relaxed line-clamp-2">
                        {item.title}
                      </p>
                      <div className="mt-1 flex items-center gap-2">
                        <span className="text-[10px] font-mono text-text-muted uppercase">
                          {item.source}
                        </span>
                        <span className="text-[10px] text-text-muted">
                          {timeAgo(item.published_at)}
                        </span>
                        <span
                          className={cn(
                            "text-[10px] font-mono font-semibold",
                            item.sentiment_score > 0 ? "text-bull" : item.sentiment_score < 0 ? "text-bear" : "text-text-muted"
                          )}
                        >
                          {item.sentiment_score > 0 ? "+" : ""}
                          {item.sentiment_score.toFixed(2)}
                        </span>
                      </div>
                    </div>
                  </div>
                </a>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
