"""Tests for sentiment analysis module."""

from app.analysis.sentiment import basic_sentiment_score


class TestBasicSentimentScore:
    def test_bullish_headline(self):
        score = basic_sentiment_score("Stocks surge to record high on strong earnings")
        assert score > 0

    def test_bearish_headline(self):
        score = basic_sentiment_score("Markets crash amid recession fears")
        assert score < 0

    def test_neutral_headline(self):
        score = basic_sentiment_score("Company announces quarterly results")
        assert score == 0.0

    def test_score_in_valid_range(self):
        headlines = [
            "Bull market continues with massive rally",
            "Economy faces severe recession and decline",
            "Weather is nice today",
            "Stocks plunge as crisis deepens with fear",
        ]
        for h in headlines:
            score = basic_sentiment_score(h)
            assert -1.0 <= score <= 1.0

    def test_empty_string(self):
        assert basic_sentiment_score("") == 0.0

    def test_mixed_signals(self):
        score = basic_sentiment_score("Stocks rally despite recession fears")
        # Has both bullish and bearish words
        assert isinstance(score, float)
