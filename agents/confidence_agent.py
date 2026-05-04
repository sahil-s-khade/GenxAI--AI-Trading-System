def calculate_confidence(rule_signal, ml_signal, rsi, sentiment=None, market_sentiment=None):

    confidence = 50

    if rule_signal == ml_signal:
        confidence += 20

    if rsi < 30 or rsi > 70:
        confidence += 15

    if rule_signal != "HOLD":
        confidence += 10

    # Stock sentiment
    if sentiment == "BULLISH":
        confidence += 5
    elif sentiment == "BEARISH":
        confidence -= 5

    # 🔥 Market sentiment
    if market_sentiment == "BULLISH":
        confidence += 5
    elif market_sentiment == "BEARISH":
        confidence -= 5

    return max(0, min(confidence, 95))