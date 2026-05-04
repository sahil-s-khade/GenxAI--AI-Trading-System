import yfinance as yf

def fetch_data(stock):
    df = yf.download(stock, period="1y", interval="1d")


    # Flatten columns if multi-level
    if isinstance(df.columns, type(df.columns)):
        if len(df.columns.names) > 1:
            df.columns = df.columns.get_level_values(0)

    return df