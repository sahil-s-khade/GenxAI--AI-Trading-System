import yfinance as yf
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

MODEL_PATH = "models/model.pkl"

def prepare_data(stock="RELIANCE.NS"):
    df = yf.download(stock, period="1y")

    # Flatten columns if needed
    if hasattr(df.columns, "names") and len(df.columns.names) > 1:
        df.columns = df.columns.get_level_values(0)

    df['Return'] = df['Close'].pct_change()
    df['MA50'] = df['Close'].rolling(50).mean()
    df['RSI'] = df['Close'].rolling(14).mean()

    df = df.dropna()

    df['Target'] = (df['Return'].shift(-1) > 0).astype(int)

    X = df[['Return', 'MA50', 'RSI']]
    y = df['Target']

    return X, y


def train_model():
    X, y = prepare_data()

    model = RandomForestClassifier(n_estimators=100)
    model.fit(X, y)

    joblib.dump(model, MODEL_PATH)
    print("✅ Model trained & saved")


def load_model():
    if not os.path.exists(MODEL_PATH):
        train_model()
    return joblib.load(MODEL_PATH)


import pandas as pd

def predict(df):
    if df is None or len(df) == 0:
        return 0  # default SELL

    model = load_model()

    df['Return'] = df['Close'].pct_change()
    df = df.dropna()

    if len(df) == 0:
        return 0

    latest = df.iloc[-1]

    import pandas as pd
    features = pd.DataFrame([{
        'Return': latest['Return'].item(),
        'MA50': latest['MA50'].item(),
        'RSI': latest['RSI'].item()
    }])

    prediction = model.predict(features)[0]

    return prediction