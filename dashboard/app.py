import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from agents.data_agent import fetch_data
from utils.indicators import add_indicators
from agents.strategy_agent import generate_signal
from agents.ml_agent import predict
from agents.confidence_agent import calculate_confidence
from agents.portfolio_agent import allocate_portfolio
from agents.news_agent import get_news_sentiment, get_market_news
from utils.config import STOCKS

st.set_page_config(page_title="GenXAI Terminal", page_icon="⚡", layout="wide")

# ── Minimal CSS only (no complex HTML blocks) ──────────────────
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Space+Mono:wght@400;700&display=swap');
html,body,[class*="css"],.stApp{font-family:'Space Grotesk',sans-serif!important;background:#060810!important;color:#e2e8f0!important;}
.stApp,.stApp>div,.block-container{background:#060810!important;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{padding:1rem 2rem!important;max-width:100%!important;}
section[data-testid="stSidebar"]{background:#080a12!important;border-right:1px solid rgba(255,255,255,0.07)!important;}
section[data-testid="stSidebar"] *{background:transparent!important;}
div[data-testid="stMetric"]{background:rgba(255,255,255,0.03)!important;border:1px solid rgba(255,255,255,0.07)!important;border-radius:12px!important;padding:14px 16px!important;}
div[data-testid="stMetricLabel"] p{color:#475569!important;font-size:11px!important;letter-spacing:1px;text-transform:uppercase;}
div[data-testid="stMetricValue"]{color:#e2e8f0!important;font-family:'Space Mono',monospace!important;}
div[data-testid="stSelectbox"]>div>div{background:rgba(255,255,255,0.06)!important;border:1px solid rgba(255,255,255,0.1)!important;border-radius:10px!important;color:#e2e8f0!important;}
div[data-testid="stCheckbox"] label{color:#94a3b8!important;font-size:13px!important;}
div[data-testid="stTabs"]>div>div>div>button{background:rgba(255,255,255,0.03)!important;border:1px solid rgba(255,255,255,0.07)!important;border-radius:8px!important;color:#64748b!important;font-size:13px!important;margin-right:6px!important;}
div[data-testid="stTabs"]>div>div>div>button[aria-selected="true"]{background:rgba(99,102,241,0.15)!important;color:#818cf8!important;border-color:rgba(99,102,241,0.3)!important;}
div[data-testid="stExpander"]{background:rgba(255,255,255,0.02)!important;border:1px solid rgba(255,255,255,0.06)!important;border-radius:10px!important;}
div[data-testid="stExpander"] summary p{color:#64748b!important;font-size:12px!important;}
div[data-testid="stDownloadButton"] button{background:rgba(99,102,241,0.12)!important;border:1px solid rgba(99,102,241,0.3)!important;color:#818cf8!important;border-radius:8px!important;}
div[data-testid="stInfo"]{background:rgba(99,102,241,0.08)!important;border:1px solid rgba(99,102,241,0.2)!important;border-radius:10px!important;}
div[data-testid="stVerticalBlock"],div[data-testid="stHorizontalBlock"],div[data-testid="column"]{background:transparent!important;}
@keyframes gxpulse{0%{box-shadow:0 0 0 0 rgba(16,185,129,0.7);}70%{box-shadow:0 0 0 8px rgba(16,185,129,0);}100%{box-shadow:0 0 0 0 rgba(16,185,129,0);}}
.pulse{animation:gxpulse 1.5s infinite;}
</style>""", unsafe_allow_html=True)

# ── Helpers ────────────────────────────────────────────────────
def sig_color(s): return {"BUY":"#10b981","SELL":"#ef4444","HOLD":"#f59e0b"}.get(s,"#818cf8")

def rsi_info(r):
    if r<40: return "#10b981","Oversold"
    if r<60: return "#f59e0b","Neutral"
    return "#ef4444","Overbought"

def risk_info(c,r):
    if c>=70 and (r<35 or r>68): return "HIGH","rgba(239,68,68,0.15)","#ef4444"
    if c>=55: return "MEDIUM","rgba(251,191,36,0.12)","#f59e0b"
    return "LOW","rgba(16,185,129,0.12)","#10b981"

def sent_colors(s):
    s=str(s).upper()
    if any(w in s for w in ["BULL","POS"]): return "rgba(16,185,129,0.08)","1px solid rgba(16,185,129,0.22)","#10b981"
    if any(w in s for w in ["BEAR","NEG"]): return "rgba(239,68,68,0.08)","1px solid rgba(239,68,68,0.22)","#ef4444"
    return "rgba(251,191,36,0.08)","1px solid rgba(251,191,36,0.22)","#f59e0b"

def badge(sig):
    c=sig_color(sig)
    return f'<span style="background:{c}22;color:{c};border-radius:99px;padding:3px 11px;font-size:11px;font-weight:700;letter-spacing:1px;font-family:Space Mono,monospace;">{sig}</span>'

def bar(color,pct,h=5):
    return f'<div style="height:{h}px;background:rgba(255,255,255,0.07);border-radius:3px;overflow:hidden;"><div style="height:100%;width:{min(pct,100)}%;background:{color};border-radius:3px;"></div></div>'

def scard(label,val,col,sub):   # stat card via markdown — single line
    return f'<div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.07);border-radius:14px;padding:18px;"><div style="font-size:10px;color:#475569;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:8px;">{label}</div><div style="font-size:22px;font-weight:700;font-family:Space Mono,monospace;color:{col};line-height:1;">{val}</div><div style="font-size:11px;color:#475569;margin-top:6px;">{sub}</div></div>'


# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div style="padding:20px 16px 14px;border-bottom:1px solid rgba(255,255,255,0.06);display:flex;align-items:center;gap:10px;"><div style="width:30px;height:30px;background:linear-gradient(135deg,#6366f1,#10b981);border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:15px;">⚡</div><div><div style="font-size:14px;font-weight:700;color:#fff;">GenXAI</div><div style="font-size:9px;color:#334155;letter-spacing:2px;text-transform:uppercase;">Trading Terminal</div></div></div>', unsafe_allow_html=True)
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.markdown('<p style="font-size:10px;color:#475569;letter-spacing:2px;text-transform:uppercase;margin-bottom:4px;">Select Stock</p>', unsafe_allow_html=True)
    selected_stock = st.selectbox("Select Stock", STOCKS, label_visibility="collapsed")
    show_all = st.checkbox("Show All Stocks", value=True)
    st.markdown('<p style="font-size:10px;color:#475569;letter-spacing:2px;text-transform:uppercase;margin-bottom:4px;margin-top:10px;">Signal Filter</p>', unsafe_allow_html=True)
    sig_filter = st.selectbox("Signal Filter", ["ALL","BUY","SELL","HOLD"], label_visibility="collapsed")
    market_pill_ph = st.empty()


# ── Data ───────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_data(stocks):
    results, charts = [], {}
    for stock in stocks:
        try:
            df = fetch_data(stock)
            if df is None or len(df)<30: continue
            df = add_indicators(df)
            if df is None or len(df)<30: continue
            rule = generate_signal(df)
            ml   = "BUY" if predict(df)==1 else "SELL"
            lat  = df.iloc[-1]
            rsi  = float(lat['RSI'])
            price= float(lat['Close'])
            sent, score, _ = get_news_sentiment(stock)
            conf = calculate_confidence(rule, ml, rsi, sent, "NEUTRAL")
            results.append({"Stock":stock,"Signal":ml,"Rule":rule,"Confidence":conf,"RSI":round(rsi,2),"Price":round(price,2),"Sentiment":sent,"Score":score})
            charts[stock] = df[['Close']].tail(120)
        except: pass
    return results, charts

mkt_sent, mkt_score, mkt_news = get_market_news()
with st.spinner("Loading signals..."):
    results, charts = load_data(STOCKS)

df = pd.DataFrame(results)
if not df.empty:
    if not show_all: df = df[df["Stock"]==selected_stock]
    if sig_filter!="ALL": df = df[df["Signal"]==sig_filter]

# Sidebar sentiment pill
bg,bd,col = sent_colors(mkt_sent)
market_pill_ph.markdown(f'<div style="margin:12px;padding:14px;border-radius:12px;background:{bg};border:{bd};"><div style="font-size:9px;color:#475569;letter-spacing:2px;text-transform:uppercase;margin-bottom:4px;">Market Sentiment</div><div style="font-size:18px;font-weight:700;font-family:Space Mono,monospace;color:{col};">{mkt_sent}</div><div style="font-size:11px;color:#475569;margin-top:2px;">Score: {mkt_score} · NSE/BSE</div></div>', unsafe_allow_html=True)


# ── Header ─────────────────────────────────────────────────────
now = datetime.now().strftime("%d %b %Y · %H:%M IST")
hcol1, hcol2 = st.columns([4,1])
with hcol1:
    st.markdown(f'<div style="padding:16px 0 12px;border-bottom:1px solid rgba(255,255,255,0.06);margin-bottom:16px;display:flex;align-items:center;gap:14px;"><div style="width:36px;height:36px;background:linear-gradient(135deg,#6366f1,#10b981);border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:17px;">⚡</div><div><div style="font-size:18px;font-weight:700;color:#fff;">GenXAI Trading Terminal</div><div style="font-size:10px;color:#475569;letter-spacing:1px;text-transform:uppercase;margin-top:2px;">NSE · BSE · Real-time AI Signals</div></div></div>', unsafe_allow_html=True)
with hcol2:
    st.markdown(f'<div style="padding:16px 0 12px;border-bottom:1px solid rgba(255,255,255,0.06);margin-bottom:16px;display:flex;align-items:center;justify-content:flex-end;gap:12px;"><span style="font-size:12px;color:#475569;">{now}</span><span style="display:flex;align-items:center;gap:7px;background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.25);border-radius:99px;padding:6px 14px;font-size:12px;font-weight:600;color:#10b981;"><span class="pulse" style="width:7px;height:7px;background:#10b981;border-radius:50%;display:inline-block;"></span>LIVE</span></div>', unsafe_allow_html=True)


# ── Stats row ──────────────────────────────────────────────────
buys  = len(df[df["Signal"]=="BUY"])  if not df.empty else 0
sells = len(df[df["Signal"]=="SELL"]) if not df.empty else 0
holds = len(df[df["Signal"]=="HOLD"]) if not df.empty else 0
top_c  = df["Confidence"].max() if not df.empty else 0
top_st = df.loc[df["Confidence"].idxmax(),"Stock"] if not df.empty else "—"
avg_r  = df["RSI"].mean() if not df.empty else 0

sc1,sc2,sc3,sc4,sc5 = st.columns(5, gap="small")
sc1.markdown(scard("Stocks Tracked", len(df), "#e2e8f0", f"{buys} Buy · {sells} Sell · {holds} Hold"), unsafe_allow_html=True)
sc2.markdown(scard("Top Confidence", f"{top_c}%", "#10b981", top_st), unsafe_allow_html=True)
sc3.markdown(scard("Avg RSI", f"{avg_r:.1f}", "#818cf8", "Neutral zone" if 40<=avg_r<=60 else "Watch closely"), unsafe_allow_html=True)
sc4.markdown(scard("Market Score", mkt_score, "#f59e0b", mkt_sent), unsafe_allow_html=True)
sc5.markdown(scard("Signal Quality", buys+sells, "#6366f1", "Actionable signals"), unsafe_allow_html=True)
st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)


# ── Tabs ───────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📊  Overview","🃏  Trade Cards","📋  Scanner Table","💼  Portfolio"])


# ════════════════════════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ════════════════════════════════════════════════════════════════
with tab1:
    ov_left, ov_right = st.columns([1.6,1], gap="medium")

    with ov_left:
        # Market sentiment boxes
        bg1,bd1,c1 = sent_colors(mkt_sent)
        ms1, ms2 = st.columns(2)
        ms1.markdown(f'<div style="background:{bg1};border:{bd1};border-radius:12px;padding:16px;"><div style="font-size:10px;color:#475569;letter-spacing:1px;text-transform:uppercase;margin-bottom:4px;">Sentiment</div><div style="font-size:20px;font-weight:700;font-family:Space Mono,monospace;color:{c1};">{mkt_sent}</div></div>', unsafe_allow_html=True)
        ms2.markdown(f'<div style="background:rgba(251,191,36,0.06);border:1px solid rgba(251,191,36,0.2);border-radius:12px;padding:16px;"><div style="font-size:10px;color:#475569;letter-spacing:1px;text-transform:uppercase;margin-bottom:4px;">Market Score</div><div style="font-size:20px;font-weight:700;font-family:Space Mono,monospace;color:#f59e0b;">{mkt_score}</div></div>', unsafe_allow_html=True)

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        # News — use native st.write to avoid HTML rendering issue
        st.markdown('<div style="font-size:10px;color:#475569;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:8px;padding-bottom:6px;border-bottom:1px solid rgba(255,255,255,0.06);">📰 Latest News</div>', unsafe_allow_html=True)
        for n in (mkt_news or [])[:5]:
            news_text = str(n).strip()
            if not news_text: continue
            dot_col = "#10b981" if any(w in news_text.lower() for w in ["rise","gain","bull","up","growth"]) else "#ef4444" if any(w in news_text.lower() for w in ["fall","drop","bear","loss","down"]) else "#64748b"
            nc1, nc2 = st.columns([0.03, 0.97])
            nc1.markdown(f'<div style="width:6px;height:6px;border-radius:50%;background:{dot_col};margin-top:6px;"></div>', unsafe_allow_html=True)
            nc2.markdown(f'<span style="font-size:12px;color:#64748b;line-height:1.5;">{news_text}</span>', unsafe_allow_html=True)

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        # Price chart
        if selected_stock in charts:
            dc = charts[selected_stock]
            sel = df[df["Stock"]==selected_stock] if not df.empty else pd.DataFrame()
            sc_color = sig_color(sel.iloc[0]["Signal"]) if not sel.empty else "#6366f1"

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=dc.index, y=dc['Close'], mode='lines',
                line=dict(color='#6366f1',width=2.5), fill='tozeroy',
                fillcolor='rgba(99,102,241,0.06)', name=selected_stock,
                hovertemplate='<b>%{x|%d %b %Y}</b><br>₹%{y:,.2f}<extra></extra>'))
            if not sel.empty:
                fig.add_trace(go.Scatter(x=[dc.index[-1]], y=[dc['Close'].iloc[-1]],
                    mode='markers+text', marker=dict(size=11,color=sc_color,symbol='diamond'),
                    text=[sel.iloc[0]["Signal"]], textposition='top center',
                    textfont=dict(color=sc_color,size=11,family='Space Mono'), name='Signal'))
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(255,255,255,0.015)',
                font=dict(family='Space Grotesk',color='#64748b',size=11),
                margin=dict(l=0,r=0,t=10,b=0), height=200, showlegend=False,
                xaxis=dict(showgrid=False,zeroline=False,tickfont=dict(size=10,color='#334155'),showline=False),
                yaxis=dict(showgrid=True,gridcolor='rgba(255,255,255,0.04)',zeroline=False,
                           tickfont=dict(size=10,color='#334155'),tickprefix='₹'),
                hovermode='x unified')
            st.markdown(f'<div style="font-size:10px;color:#475569;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:6px;">📈 {selected_stock} — Price History</div>', unsafe_allow_html=True)
            st.plotly_chart(fig, width='stretch', config={'displayModeBar':False})

    with ov_right:
        if not df.empty:
            top = df.loc[df["Confidence"].idxmax()]
            sc_col = sig_color(top["Signal"])
            rc,_   = rsi_info(top["RSI"])
            rl,rb,rc2 = risk_info(top["Confidence"],top["RSI"])

            # Top trade — built with native columns to avoid HTML rendering issue
            st.markdown('<div style="font-size:10px;color:#10b981;letter-spacing:2px;text-transform:uppercase;margin-bottom:6px;">🚀 Highest Confidence Signal</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="font-size:20px;font-weight:700;font-family:Space Mono,monospace;color:#fff;">{top["Stock"]}</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="font-size:32px;font-weight:700;color:{sc_col};line-height:1;margin-bottom:12px;">{top["Signal"]}</div>', unsafe_allow_html=True)

            tt1,tt2 = st.columns(2)
            tt1.markdown(f'<div style="background:rgba(255,255,255,0.04);border-radius:9px;padding:10px;"><div style="font-size:10px;color:#475569;margin-bottom:3px;">Confidence</div><div style="font-size:18px;font-weight:700;font-family:Space Mono,monospace;color:{sc_col};">{top["Confidence"]}%</div></div>', unsafe_allow_html=True)
            tt2.markdown(f'<div style="background:rgba(255,255,255,0.04);border-radius:9px;padding:10px;"><div style="font-size:10px;color:#475569;margin-bottom:3px;">RSI</div><div style="font-size:18px;font-weight:700;font-family:Space Mono,monospace;color:{rc};">{top["RSI"]}</div></div>', unsafe_allow_html=True)
            tt3,tt4 = st.columns(2)
            tt3.markdown(f'<div style="background:rgba(255,255,255,0.04);border-radius:9px;padding:10px;"><div style="font-size:10px;color:#475569;margin-bottom:3px;">Price</div><div style="font-size:16px;font-weight:700;font-family:Space Mono,monospace;color:#e2e8f0;">₹{top["Price"]}</div></div>', unsafe_allow_html=True)
            tt4.markdown(f'<div style="background:rgba(255,255,255,0.04);border-radius:9px;padding:10px;"><div style="font-size:10px;color:#475569;margin-bottom:3px;">Risk</div><div style="font-size:13px;font-weight:700;display:inline-block;padding:3px 10px;border-radius:6px;background:{rb};color:{rc2};">{rl}</div></div>', unsafe_allow_html=True)
            st.markdown(f'<div style="margin-top:10px;">{bar(sc_col, top["Confidence"])}</div>', unsafe_allow_html=True)

            st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
            st.markdown('<div style="font-size:10px;color:#475569;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:8px;padding-bottom:6px;border-bottom:1px solid rgba(255,255,255,0.06);">📡 Signal Summary</div>', unsafe_allow_html=True)

            for _, row in df.iterrows():
                rc_col = sig_color(row['Signal'])
                sa,sb,sc_ = st.columns([2,1,1])
                sa.markdown(f'<span style="font-size:13px;font-weight:700;font-family:Space Mono,monospace;color:#e2e8f0;">{row["Stock"]}</span>', unsafe_allow_html=True)
                sb.markdown(badge(row["Signal"]), unsafe_allow_html=True)
                sc_.markdown(f'<span style="font-size:13px;font-weight:700;font-family:Space Mono,monospace;color:{rc_col};">{row["Confidence"]}%</span>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# TAB 2 — TRADE CARDS  (native Streamlit layout — no HTML blocks)
# ════════════════════════════════════════════════════════════════
with tab2:
    if df.empty:
        st.info("No signals match current filters.")
    else:
        rows_list = list(df.iterrows())
        for chunk_start in range(0, len(rows_list), 3):
            chunk = rows_list[chunk_start:chunk_start+3]
            card_cols = st.columns(len(chunk), gap="medium")

            for col_idx, (_, row) in enumerate(chunk):
                sig      = row['Signal']
                sc_col   = sig_color(sig)
                rc_col,rsi_lbl = rsi_info(row['RSI'])
                rl,rb,rc2  = risk_info(row['Confidence'], row['RSI'])
                conf_pct   = float(row['Confidence'])
                rsi_pct    = float(row['RSI'])
                agree      = "✓ Rule + ML agree" if row.get('Rule',sig)==sig else "✗ Rule vs ML disagree"
                rsi_why    = f"{'↑ Oversold' if row['RSI']<40 else '↓ Overbought' if row['RSI']>60 else '→ Neutral'} RSI ({row['RSI']})"

                # Card background based on signal
                bg_map = {"BUY":"rgba(16,185,129,0.05)","SELL":"rgba(239,68,68,0.05)","HOLD":"rgba(251,191,36,0.05)"}
                bd_map = {"BUY":"rgba(16,185,129,0.22)","SELL":"rgba(239,68,68,0.22)","HOLD":"rgba(251,191,36,0.22)"}
                card_bg = bg_map.get(sig,"rgba(255,255,255,0.03)")
                card_bd = bd_map.get(sig,"rgba(255,255,255,0.1)")

                with card_cols[col_idx]:
                    # Card container top border line
                    st.markdown(f'<div style="height:3px;background:{sc_col};border-radius:3px 3px 0 0;margin-bottom:0;"></div>', unsafe_allow_html=True)
                    st.markdown(f'<div style="background:{card_bg};border:1px solid {card_bd};border-top:none;border-radius:0 0 14px 14px;padding:16px;">', unsafe_allow_html=True)

                    # Stock name + signal badge row
                    nh, bh = st.columns([2,1])
                    nh.markdown(f'<div style="font-size:16px;font-weight:700;font-family:Space Mono,monospace;color:#fff;">{row["Stock"]}</div><div style="font-size:12px;color:#475569;font-family:Space Mono,monospace;">₹{row["Price"]}</div>', unsafe_allow_html=True)
                    bh.markdown(f'<div style="text-align:right;">{badge(sig)}<br><span style="font-size:10px;font-weight:700;padding:2px 8px;border-radius:5px;background:{rb};color:{rc2};">{rl} RISK</span></div>', unsafe_allow_html=True)

                    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

                    # 3 metric boxes
                    m1,m2,m3 = st.columns(3)
                    m1.markdown(f'<div style="background:rgba(255,255,255,0.05);border-radius:8px;padding:9px;text-align:center;"><div style="font-size:9px;color:#475569;text-transform:uppercase;letter-spacing:1px;">Confidence</div><div style="font-size:16px;font-weight:700;font-family:Space Mono,monospace;color:{sc_col};">{conf_pct:.0f}%</div></div>', unsafe_allow_html=True)
                    m2.markdown(f'<div style="background:rgba(255,255,255,0.05);border-radius:8px;padding:9px;text-align:center;"><div style="font-size:9px;color:#475569;text-transform:uppercase;letter-spacing:1px;">RSI</div><div style="font-size:16px;font-weight:700;font-family:Space Mono,monospace;color:{rc_col};">{row["RSI"]}</div></div>', unsafe_allow_html=True)
                    m3.markdown(f'<div style="background:rgba(255,255,255,0.05);border-radius:8px;padding:9px;text-align:center;"><div style="font-size:9px;color:#475569;text-transform:uppercase;letter-spacing:1px;">Sentiment</div><div style="font-size:12px;font-weight:600;color:#818cf8;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{row["Sentiment"]}</div></div>', unsafe_allow_html=True)

                    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

                    # Confidence bar
                    st.markdown(f'<div style="font-size:10px;color:#475569;display:flex;justify-content:space-between;margin-bottom:4px;"><span>Confidence</span><span>{conf_pct:.0f}%</span></div>', unsafe_allow_html=True)
                    st.markdown(bar(sc_col, conf_pct), unsafe_allow_html=True)
                    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

                    # RSI bar
                    st.markdown(f'<div style="font-size:10px;color:#475569;display:flex;justify-content:space-between;margin-bottom:4px;"><span>RSI — {rsi_lbl}</span><span>{row["RSI"]}</span></div>', unsafe_allow_html=True)
                    st.markdown(bar(rc_col, rsi_pct), unsafe_allow_html=True)
                    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

                    # Why box — native write
                    st.markdown('<div style="background:rgba(255,255,255,0.04);border-radius:9px;padding:11px;"><div style="font-size:9px;color:#475569;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:7px;">🧠 Why this signal</div></div>', unsafe_allow_html=True)
                    st.caption(agree)
                    st.caption(rsi_why)
                    st.caption(f"📰 {row['Sentiment']}")

                    st.markdown("</div>", unsafe_allow_html=True)

                    # Mini chart
                    if row['Stock'] in charts:
                        with st.expander(f"📈 Chart"):
                            dc2 = charts[row['Stock']]
                            fig2 = go.Figure(go.Scatter(x=dc2.index, y=dc2['Close'],
                                mode='lines', line=dict(color=sc_col,width=1.8),
                                fill='tozeroy',
                                fillcolor=f'rgba({int(sc_col[1:3],16)},{int(sc_col[3:5],16)},{int(sc_col[5:7],16)},0.06)'))
                            fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                margin=dict(l=0,r=0,t=0,b=0), height=100,
                                showlegend=False,
                                xaxis=dict(visible=False),
                                yaxis=dict(visible=False))
                            st.plotly_chart(fig2, width='stretch', config={'displayModeBar':False})

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# TAB 3 — SCANNER TABLE (native st.columns — no HTML table)
# ════════════════════════════════════════════════════════════════
with tab3:
    if df.empty:
        st.info("No data to display.")
    else:
        # Header row
        h1,h2,h3,h4,h5,h6 = st.columns([1.5,1,1,1,1,1])
        hs = "font-size:10px;color:#334155;text-transform:uppercase;letter-spacing:1px;font-weight:600;padding-bottom:8px;border-bottom:1px solid rgba(255,255,255,0.06);"
        for col, lbl in zip([h1,h2,h3,h4,h5,h6],["Stock","Price","Signal","Confidence","RSI","Sentiment"]):
            col.markdown(f'<div style="{hs}">{lbl}</div>', unsafe_allow_html=True)

        # Data rows
        for idx, (_, row) in enumerate(df.iterrows()):
            sc_col = sig_color(row['Signal'])
            rc_col,_ = rsi_info(row['RSI'])
            row_bg = "rgba(255,255,255,0.01)" if idx%2==0 else "transparent"
            rs = f"padding:9px 0;border-bottom:1px solid rgba(255,255,255,0.04);background:{row_bg};"
            r1,r2,r3,r4,r5,r6 = st.columns([1.5,1,1,1,1,1])
            r1.markdown(f'<div style="{rs}font-size:13px;font-weight:700;font-family:Space Mono,monospace;color:#e2e8f0;">{row["Stock"]}</div>', unsafe_allow_html=True)
            r2.markdown(f'<div style="{rs}font-size:12px;font-family:Space Mono,monospace;color:#94a3b8;">₹{row["Price"]}</div>', unsafe_allow_html=True)
            r3.markdown(f'<div style="{rs}">{badge(row["Signal"])}</div>', unsafe_allow_html=True)
            r4.markdown(f'<div style="{rs}font-size:13px;font-weight:700;font-family:Space Mono,monospace;color:{sc_col};">{row["Confidence"]}%</div>', unsafe_allow_html=True)
            r5.markdown(f'<div style="{rs}font-size:12px;font-family:Space Mono,monospace;color:{rc_col};">{row["RSI"]}</div>', unsafe_allow_html=True)
            r6.markdown(f'<div style="{rs}font-size:12px;color:#64748b;">{row["Sentiment"]}</div>', unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        csv = df.to_csv(index=False)
        st.download_button("⬇  Export CSV", csv, f"genxai_{datetime.now().strftime('%Y%m%d_%H%M')}.csv", "text/csv")


# ════════════════════════════════════════════════════════════════
# TAB 4 — PORTFOLIO
# ════════════════════════════════════════════════════════════════
with tab4:
    if not results:
        st.info("No data available.")
    else:
        try:
            port_in = [{"stock":r["Stock"],"signal":r["Signal"],"confidence":r["Confidence"],"rsi":r["RSI"],"sentiment":r["Sentiment"]} for r in results]
            allocation = allocate_portfolio(port_in)

            st.markdown('<div style="font-size:10px;color:#475569;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:14px;">💼 Portfolio Allocation</div>', unsafe_allow_html=True)

            for ticker, pct in allocation.items():
                pa, pb, pc = st.columns([2,5,1])
                pa.markdown(f'<div style="padding:6px 0;font-size:13px;font-weight:700;font-family:Space Mono,monospace;color:#e2e8f0;">{ticker}</div>', unsafe_allow_html=True)
                pb.markdown(f'<div style="padding:10px 0;">{bar("linear-gradient(90deg,#6366f1,#10b981)", pct)}</div>', unsafe_allow_html=True)
                pc.markdown(f'<div style="padding:6px 0;font-size:13px;font-weight:700;font-family:Space Mono,monospace;color:#818cf8;text-align:right;">{pct}%</div>', unsafe_allow_html=True)

            st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

            alloc_df = pd.DataFrame(list(allocation.items()), columns=['Stock','Weight'])
            fig_pie  = px.pie(alloc_df, names='Stock', values='Weight', hole=0.45,
                color_discrete_sequence=['#6366f1','#10b981','#f59e0b','#ef4444','#818cf8','#34d399'])
            fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family='Space Grotesk',color='#94a3b8',size=12),
                margin=dict(l=0,r=0,t=10,b=0), height=280,
                legend=dict(bgcolor='rgba(0,0,0,0)',font=dict(color='#64748b',size=11)))
            fig_pie.update_traces(textposition='inside', textinfo='percent+label',
                textfont=dict(color='#fff',size=11))
            st.plotly_chart(fig_pie, width='stretch', config={'displayModeBar':False})

        except Exception as e:
            st.error(f"Portfolio error: {e}")