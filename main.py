from utils.logger import log_signal
from agents.data_agent import fetch_data
from utils.indicators import add_indicators
from agents.strategy_agent import generate_signal
from agents.ml_agent import predict
from utils.config import STOCKS
from alerts.desktop_alert import send_desktop_alert


def run():
    for stock in STOCKS:
        df = fetch_data(stock)
        df = add_indicators(df)

        rule_signal = generate_signal(df)
        ml_prediction = predict(df)
        ml_signal = "BUY" if ml_prediction == 1 else "SELL"

        # Create message
        message = f"{stock} | Rule: {rule_signal} | ML: {ml_signal}"

        # Print to terminal
        print("\n" + message)

        # Save to log file
        log_signal(message)

        # Send desktop notification
        send_desktop_alert(message)


if __name__ == "__main__":
    run()