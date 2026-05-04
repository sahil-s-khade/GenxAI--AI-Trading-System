def get_market_news():
    import requests
    from textblob import TextBlob
    from utils.config import NEWS_API_KEY

    query = "Indian stock market OR Nifty 50 OR Sensex OR RBI policy OR economy India"

    url = (
        "https://newsapi.org/v2/everything?"
        f"q={query}&language=en&sortBy=publishedAt&pageSize=5&apiKey={NEWS_API_KEY}"
    )

    try:
        response = requests.get(url, timeout=10)

        # ✅ Check HTTP status
        if response.status_code != 200:
            return "NEUTRAL", 0, ["Failed to fetch news"]

        data = response.json()
        articles = data.get("articles", [])

        # ✅ Extract headlines safely
        headlines = [
            article.get("title", "")
            for article in articles
            if article.get("title")
        ]

        if not headlines:
            return "NEUTRAL", 0, ["No market news found"]

        headlines = headlines[:3]  # limit

        # ✅ Sentiment calculation
        scores = []
        for h in headlines:
            polarity = TextBlob(h).sentiment.polarity
            scores.append(polarity)

        avg_score = sum(scores) / len(scores)

        # ✅ Sentiment classification
        if avg_score > 0.1:
            sentiment = "BULLISH"
        elif avg_score < -0.1:
            sentiment = "BEARISH"
        else:
            sentiment = "NEUTRAL"

        return sentiment, round(avg_score, 2), headlines

    except Exception as e:
        return "NEUTRAL", 0, [f"Error: {str(e)}"]

def get_news_sentiment(stock):
    import requests
    from textblob import TextBlob
    from utils.config import NEWS_API_KEY

    query_map = {
        "RELIANCE.NS": "Reliance Industries India",
        "HDFCBANK.NS": "HDFC Bank India",
        "TCS.NS": "Tata Consultancy Services India"
    }

    query = query_map.get(stock, stock.split(".")[0])

    url = (
        "https://newsapi.org/v2/everything?"
        f"q={query}&language=en&sortBy=publishedAt&pageSize=5&apiKey={NEWS_API_KEY}"
    )

    try:
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            return "NEUTRAL", 0, ["Failed to fetch news"]

        data = response.json()
        articles = data.get("articles", [])

        headlines = [
            article.get("title", "")
            for article in articles
            if article.get("title")
        ]

        if not headlines:
            return "NEUTRAL", 0, ["No stock news found"]

        headlines = headlines[:3]

        scores = []
        for h in headlines:
            polarity = TextBlob(h).sentiment.polarity
            scores.append(polarity)

        avg_score = sum(scores) / len(scores)

        if avg_score > 0.1:
            sentiment = "BULLISH"
        elif avg_score < -0.1:
            sentiment = "BEARISH"
        else:
            sentiment = "NEUTRAL"

        return sentiment, round(avg_score, 2), headlines

    except Exception as e:
        return "NEUTRAL", 0, [f"Error: {str(e)}"]