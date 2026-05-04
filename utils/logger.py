import datetime

def log_signal(message):
    with open("logs/trades.csv", "a") as f:
        f.write(f"{datetime.datetime.now()},{message}\n")