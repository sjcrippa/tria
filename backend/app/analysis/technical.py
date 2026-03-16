"""Technical analysis engine using pandas-ta."""

import pandas as pd
import pandas_ta as ta


def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Compute all technical indicators on OHLCV DataFrame.

    Expects columns: open, high, low, close, volume
    """
    if df.empty or len(df) < 30:
        return df

    # Trend indicators
    df.ta.sma(length=20, append=True)
    df.ta.sma(length=50, append=True)
    df.ta.ema(length=12, append=True)
    df.ta.ema(length=26, append=True)

    # MACD
    macd = df.ta.macd(fast=12, slow=26, signal=9, append=True)

    # RSI
    df.ta.rsi(length=14, append=True)

    # Bollinger Bands
    df.ta.bbands(length=20, std=2, append=True)

    # Stochastic
    df.ta.stoch(append=True)

    # ATR (volatility)
    df.ta.atr(length=14, append=True)

    # OBV (volume)
    df.ta.obv(append=True)

    # ADX (trend strength)
    df.ta.adx(length=14, append=True)

    # VWAP (if intraday)
    if "volume" in df.columns and len(df) > 0:
        try:
            df.ta.vwap(append=True)
        except Exception:
            pass

    return df


def generate_technical_score(df: pd.DataFrame) -> dict:
    """Generate a composite technical score from -1.0 (bearish) to +1.0 (bullish).

    Returns dict with overall score and individual signal breakdown.
    """
    if df.empty or len(df) < 50:
        return {"score": 0.0, "signals": {}, "summary": "Insufficient data"}

    latest = df.iloc[-1]
    signals = {}
    scores = []

    # 1. RSI Signal
    rsi = latest.get("RSI_14")
    if rsi is not None and not pd.isna(rsi):
        if rsi > 70:
            signals["rsi"] = {"value": rsi, "signal": "overbought", "score": -0.7}
        elif rsi > 60:
            signals["rsi"] = {"value": rsi, "signal": "bullish", "score": 0.3}
        elif rsi < 30:
            signals["rsi"] = {"value": rsi, "signal": "oversold", "score": 0.7}
        elif rsi < 40:
            signals["rsi"] = {"value": rsi, "signal": "bearish", "score": -0.3}
        else:
            signals["rsi"] = {"value": rsi, "signal": "neutral", "score": 0.0}
        scores.append(signals["rsi"]["score"])

    # 2. MACD Signal
    macd_val = latest.get("MACD_12_26_9")
    macd_signal = latest.get("MACDs_12_26_9")
    macd_hist = latest.get("MACDh_12_26_9")
    if macd_hist is not None and not pd.isna(macd_hist):
        if macd_hist > 0 and macd_val is not None and macd_val > 0:
            signals["macd"] = {"value": float(macd_hist), "signal": "bullish", "score": 0.6}
        elif macd_hist > 0:
            signals["macd"] = {"value": float(macd_hist), "signal": "mild_bullish", "score": 0.3}
        elif macd_hist < 0 and macd_val is not None and macd_val < 0:
            signals["macd"] = {"value": float(macd_hist), "signal": "bearish", "score": -0.6}
        else:
            signals["macd"] = {"value": float(macd_hist), "signal": "mild_bearish", "score": -0.3}
        scores.append(signals["macd"]["score"])

    # 3. Moving Average Crossover (SMA20 vs SMA50)
    sma20 = latest.get("SMA_20")
    sma50 = latest.get("SMA_50")
    price = latest.get("close")
    if sma20 is not None and sma50 is not None and not pd.isna(sma20) and not pd.isna(sma50):
        if price > sma20 > sma50:
            signals["ma_cross"] = {"signal": "strong_bullish", "score": 0.8}
        elif price > sma20:
            signals["ma_cross"] = {"signal": "bullish", "score": 0.4}
        elif price < sma20 < sma50:
            signals["ma_cross"] = {"signal": "strong_bearish", "score": -0.8}
        elif price < sma20:
            signals["ma_cross"] = {"signal": "bearish", "score": -0.4}
        else:
            signals["ma_cross"] = {"signal": "neutral", "score": 0.0}
        scores.append(signals["ma_cross"]["score"])

    # 4. Bollinger Bands (column name varies by pandas-ta version)
    bb_upper = next((latest.get(c) for c in latest.index if c.startswith("BBU_")), None)
    bb_lower = next((latest.get(c) for c in latest.index if c.startswith("BBL_")), None)
    bb_mid = next((latest.get(c) for c in latest.index if c.startswith("BBM_")), None)
    if bb_upper is not None and bb_lower is not None and price is not None:
        if not pd.isna(bb_upper) and not pd.isna(bb_lower):
            bb_range = bb_upper - bb_lower
            if bb_range > 0:
                bb_pos = (price - bb_lower) / bb_range
                if bb_pos > 0.95:
                    signals["bollinger"] = {"value": bb_pos, "signal": "overbought", "score": -0.5}
                elif bb_pos < 0.05:
                    signals["bollinger"] = {"value": bb_pos, "signal": "oversold", "score": 0.5}
                else:
                    signals["bollinger"] = {"value": bb_pos, "signal": "neutral", "score": 0.0}
                scores.append(signals["bollinger"]["score"])

    # 5. ADX (trend strength)
    adx = latest.get("ADX_14")
    dmp = latest.get("DMP_14")
    dmn = latest.get("DMN_14")
    if adx is not None and not pd.isna(adx):
        if adx > 25 and dmp is not None and dmn is not None:
            if not pd.isna(dmp) and not pd.isna(dmn):
                if dmp > dmn:
                    signals["adx"] = {"value": float(adx), "signal": "strong_uptrend", "score": 0.5}
                else:
                    signals["adx"] = {"value": float(adx), "signal": "strong_downtrend", "score": -0.5}
                scores.append(signals["adx"]["score"])
        else:
            signals["adx"] = {"value": float(adx), "signal": "weak_trend", "score": 0.0}

    # Composite score
    if scores:
        avg_score = sum(scores) / len(scores)
        # Clamp to [-1, 1]
        avg_score = max(-1.0, min(1.0, avg_score))
    else:
        avg_score = 0.0

    # Human-readable summary
    if avg_score > 0.6:
        summary = "Strong Buy - Multiple bullish signals aligned"
    elif avg_score > 0.3:
        summary = "Buy - Bullish momentum detected"
    elif avg_score > -0.3:
        summary = "Hold - Mixed or neutral signals"
    elif avg_score > -0.6:
        summary = "Sell - Bearish pressure building"
    else:
        summary = "Strong Sell - Multiple bearish signals aligned"

    return {
        "score": round(avg_score, 3),
        "signals": signals,
        "summary": summary,
        "indicators_count": len(scores),
    }
