def generate_signal(df):
    latest = df.iloc[-1]

    rsi = latest['RSI'].item()
    close = latest['Close'].item()
    ma50 = latest['MA50'].item()

    if rsi < 35 and close > ma50:
        return "BUY"
    elif rsi > 65:
        return "SELL"
    else:
        return "HOLD"