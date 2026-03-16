"use client";

import { useState, useEffect } from "react";
import { Card, CardHeader, CardTitle } from "@/components/ui/Card";
import { cn, timeAgo } from "@/lib/utils";
import { api, type NewsWithSentiment } from "@/lib/api";

export function NewsFeed() {
  const [news, setNews] = useState<NewsWithSentiment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.analysis
      .news(20)
      .then((res) => setNews(res.news))
      .catch(() => setNews([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <Card className="h-full">
      <CardHeader>
        <CardTitle>Live News Feed</CardTitle>
        <span className="flex items-center gap-1.5">
          <span className="h-1.5 w-1.5 rounded-full bg-bull animate-pulse" />
          <span className="text-[10px] font-mono text-text-muted">{news.length} articles</span>
        </span>
      </CardHeader>

      <div className="space-y-0 max-h-[calc(100vh-220px)] overflow-y-auto pr-1">
        {loading ? (
          <div className="space-y-3">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="animate-pulse space-y-1.5 border-b border-border/50 pb-3">
                <div className="h-3 w-3/4 rounded bg-bg-hover" />
                <div className="h-3 w-1/2 rounded bg-bg-hover" />
              </div>
            ))}
          </div>
        ) : (
          news.map((item, i) => (
            <a
              key={`${item.url}-${i}`}
              href={item.url}
              target="_blank"
              rel="noopener noreferrer"
              className="block border-b border-border/30 py-2.5 transition-colors hover:bg-bg-hover/50 px-1 -mx-1 rounded"
            >
              <div className="flex items-start gap-2">
                {/* Sentiment dot */}
                <div
                  className={cn(
                    "mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full",
                    item.sentiment_score > 0.1
                      ? "bg-bull"
                      : item.sentiment_score < -0.1
                        ? "bg-bear"
                        : "bg-text-muted"
                  )}
                />
                <div className="min-w-0 flex-1">
                  <p className="text-xs leading-relaxed text-text-primary line-clamp-2">
                    {item.title}
                  </p>
                  <div className="mt-1 flex items-center gap-2">
                    <span className="text-[10px] font-mono uppercase text-text-muted">
                      {item.source}
                    </span>
                    <span className="text-[10px] text-text-muted">
                      {timeAgo(item.published_at)}
                    </span>
                  </div>
                </div>
              </div>
            </a>
          ))
        )}
      </div>
    </Card>
  );
}
