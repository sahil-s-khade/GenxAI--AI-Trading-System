from utils.config import CAPITAL, RISK_PER_TRADE

def calculate_position(df):
    latest = df.iloc[-1]

    price = latest['Close'].item()

    # Risk per trade
    risk_amount = CAPITAL * RISK_PER_TRADE

    # Stop loss = 2% below price
    stop_loss = price * 0.98

    # Risk per share
    risk_per_share = price - stop_loss

    # Quantity calculation
    quantity = int(risk_amount / risk_per_share) if risk_per_share > 0 else 0

    return {
        "price": round(price, 2),
        "stop_loss": round(stop_loss, 2),
        "quantity": quantity,
        "risk_amount": round(risk_amount, 2)
    }