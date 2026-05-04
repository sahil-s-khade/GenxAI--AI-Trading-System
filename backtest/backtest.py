import pandas as pd
from agents.strategy_agent import generate_signal
from utils.indicators import add_indicators

def run_backtest(df, initial_capital=10000):
    df = add_indicators(df).copy()

    capital = initial_capital
    position = 0  # number of shares
    equity_curve = []

    trades = []

    for i in range(1, len(df)):
        window = df.iloc[:i+1]
        signal = generate_signal(window)

        price = float(window.iloc[-1]['Close'])

        # BUY
        if signal == "BUY" and position == 0:
            qty = capital // price
            if qty > 0:
                position = qty
                capital -= qty * price
                trades.append(("BUY", price, qty))

        # SELL
        elif signal == "SELL" and position > 0:
            capital += position * price
            trades.append(("SELL", price, position))
            position = 0

        # mark-to-market
        total_value = capital + position * price
        equity_curve.append(total_value)

    result = {
        "final_value": round(equity_curve[-1], 2) if equity_curve else initial_capital,
        "return_pct": round((equity_curve[-1] - initial_capital) / initial_capital * 100, 2) if equity_curve else 0,
        "trades": trades,
        "equity_curve": equity_curve
    }

    return result