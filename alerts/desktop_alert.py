# Prevent duplicate alerts
if "sent_alerts" not in st.session_state:
    st.session_state.sent_alerts = set()

alert_key = f"{row['Stock']}_{row['Signal']}"

if row["Confidence"] > 60 and alert_key not in st.session_state.sent_alerts:

    message = f"""
🚀 GenXAI ALERT

Stock: {row['Stock']}
Signal: {row['Signal']}
Confidence: {row['Confidence']}%
RSI: {row['RSI']}
"""

    send_desktop_alert(message)

    st.session_state.sent_alerts.add(alert_key)