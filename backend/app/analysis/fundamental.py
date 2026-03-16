"""Fundamental analysis - financial ratios and macro indicators."""

import yfinance as yf


def analyze_fundamentals(symbol: str) -> dict:
    """Analyze fundamental data for a stock/asset.

    Returns a score from -1.0 to +1.0 and detailed breakdown.
    """
    ticker = yf.Ticker(symbol)
    info = ticker.info

    if not info or not info.get("symbol"):
        return {"score": 0.0, "metrics": {}, "summary": "No fundamental data available"}

    metrics = {}
    scores = []

    # P/E Ratio
    pe = info.get("trailingPE") or info.get("forwardPE")
    if pe is not None:
        metrics["pe_ratio"] = pe
        if pe < 10:
            scores.append(0.6)  # Undervalued
        elif pe < 20:
            scores.append(0.3)  # Fair value
        elif pe < 35:
            scores.append(-0.2)  # Slightly overvalued
        else:
            scores.append(-0.6)  # Overvalued

    # P/B Ratio
    pb = info.get("priceToBook")
    if pb is not None:
        metrics["pb_ratio"] = pb
        if pb < 1:
            scores.append(0.5)
        elif pb < 3:
            scores.append(0.1)
        else:
            scores.append(-0.4)

    # Profit margins
    margin = info.get("profitMargins")
    if margin is not None:
        metrics["profit_margin"] = margin
        if margin > 0.2:
            scores.append(0.5)
        elif margin > 0.1:
            scores.append(0.2)
        elif margin > 0:
            scores.append(-0.1)
        else:
            scores.append(-0.5)

    # Revenue growth
    rev_growth = info.get("revenueGrowth")
    if rev_growth is not None:
        metrics["revenue_growth"] = rev_growth
        if rev_growth > 0.2:
            scores.append(0.6)
        elif rev_growth > 0.05:
            scores.append(0.2)
        elif rev_growth > -0.05:
            scores.append(0.0)
        else:
            scores.append(-0.5)

    # Debt to equity
    de = info.get("debtToEquity")
    if de is not None:
        metrics["debt_to_equity"] = de
        if de < 50:
            scores.append(0.3)
        elif de < 100:
            scores.append(0.0)
        elif de < 200:
            scores.append(-0.3)
        else:
            scores.append(-0.6)

    # ROE
    roe = info.get("returnOnEquity")
    if roe is not None:
        metrics["roe"] = roe
        if roe > 0.2:
            scores.append(0.5)
        elif roe > 0.1:
            scores.append(0.2)
        elif roe > 0:
            scores.append(0.0)
        else:
            scores.append(-0.4)

    # Free cash flow
    fcf = info.get("freeCashflow")
    if fcf is not None:
        metrics["free_cashflow"] = fcf
        scores.append(0.3 if fcf > 0 else -0.4)

    # Composite score
    if scores:
        avg_score = sum(scores) / len(scores)
        avg_score = max(-1.0, min(1.0, avg_score))
    else:
        avg_score = 0.0

    if avg_score > 0.3:
        summary = "Fundamentally strong - good value metrics"
    elif avg_score > -0.3:
        summary = "Mixed fundamentals - some concerns"
    else:
        summary = "Weak fundamentals - caution advised"

    return {
        "score": round(avg_score, 3),
        "metrics": metrics,
        "summary": summary,
        "sector": info.get("sector", ""),
        "industry": info.get("industry", ""),
        "market_cap": info.get("marketCap"),
    }
