# ⚡ GenXAI Trading Terminal

A professional AI-powered trading dashboard built with Streamlit for real-time stock analysis, signal generation, and portfolio insights.

---

## 🚀 Features

### 📊 AI Trading Signals

* Rule-based + Machine Learning signals
* BUY / SELL / HOLD classification
* Confidence scoring system

### 📈 Technical Indicators

* RSI-based analysis
* Trend detection
* Signal validation

### 🧠 AI Confidence Engine

* Combines:

  * Rule signal
  * ML prediction
  * RSI levels
  * Market sentiment

---

### 🌍 Market Intelligence

* Live market sentiment
* News-based sentiment analysis
* Sentiment scoring system

---

### 🃏 Trade Cards (Client-Friendly UI)

* Clean visual cards for each stock
* Confidence progress bars
* RSI heat indicators
* Risk classification (LOW / MEDIUM / HIGH)

---

### 📋 Market Scanner

* Multi-stock scanning
* Filter by signal (BUY / SELL / HOLD)
* Top opportunities ranking

---

### 💼 Portfolio Allocation

* AI-based portfolio distribution
* Pie chart visualization
* Weighted allocation system

---

### 🔔 Alerts System

* Desktop alerts for high-confidence trades
* Smart trigger (no duplicate alerts)

---

## 🏗️ Project Structure

```bash
ai_trading_system/
│
├── dashboard/
│   └── app.py              # Main Streamlit dashboard
│
├── agents/
│   ├── data_agent.py
│   ├── strategy_agent.py
│   ├── ml_agent.py
│   ├── risk_agent.py
│   ├── confidence_agent.py
│   ├── portfolio_agent.py
│   ├── news_agent.py
│
├── utils/
│   ├── indicators.py
│   └── config.py
│
├── alerts/
│   └── desktop_alert.py
│
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/sahil-s-khade/genxai-trading.git
cd genxai-trading
```

### 2. Create virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Run the Dashboard

```bash
streamlit run dashboard/app.py
```

---

## 📊 How It Works

```text
Market Data → Indicators → Signals → Confidence → UI Dashboard → Alerts
```

---

## 🔐 Configuration

Edit stock list in:

```bash
utils/config.py
```

Example:

```python
STOCKS = [
    "RELIANCE.NS", "TCS.NS", "INFY.NS",
    "HDFCBANK.NS", "ICICIBANK.NS"
]
```

---

## ⚠️ Disclaimer

This project is for educational purposes only.

* Not financial advice
* Trading involves risk
* Always validate before real trading

---

## 🚀 Future Improvements

* Systems Desktop Alerts
* Auto trading integration (broker API)
* Backtesting engine improvements
* Live WebSocket data feed
* Strategy optimization (AI tuning)

---

## 👨‍💻 Author

Built with ❤️ using Streamlit + AI

---

## ⭐ Support

If you like this project:

* Star ⭐ the repo
* Share with others
* Build on top of it
