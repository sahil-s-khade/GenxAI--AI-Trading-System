import ta

def add_indicators(df):
    # Force Close to 1D
    close = df['Close']

    # Fix if it's DataFrame (2D)
    if hasattr(close, "shape") and len(close.shape) > 1:
        close = close.iloc[:, 0]

    # Indicators
    df['RSI'] = ta.momentum.RSIIndicator(close).rsi()
    df['MA50'] = close.rolling(50).mean()

    # Clean NaN rows
    df = df.dropna()

    return df