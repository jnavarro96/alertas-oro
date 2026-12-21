import os
import requests
import yfinance as yf
import pandas as pd

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

LOOKBACK_BARS = 5
MIN_ATR = 0.55
SL_DOLLARS = 0.65
TP_DOLLARS = 1.30

def send_telegram(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": text}, timeout=10)

def check_signal():
    df = yf.download("GC=F", period="5d", interval="5m", progress=False)
    if df is None or len(df) < 20:
        return

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    high_low = df["High"] - df["Low"]
    high_close = (df["High"] - df["Close"].shift()).abs()
    low_close = (df["Low"] - df["Close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = float(tr.rolling(14).mean().iloc[-2])

    if pd.isna(atr) or atr < MIN_ATR:
        return

    prev_bars = df.iloc[-(LOOKBACK_BARS + 2):-2]
    range_high = float(prev_bars["High"].max())
    range_low = float(prev_bars["Low"].min())
    last_close = float(df["Close"].iloc[-2])

    if last_close > range_high:
        send_telegram(
            f"🟢 SEÑAL COMPRA ORO (XAUUSDm)\n"
            f"Acción: BUY al precio actual de MT5\n"
            f"Stop Loss: -${SL_DOLLARS:.2f} (650 pts)\n"
            f"Take Profit: +${TP_DOLLARS:.2f} (1300 pts)\n"
            f"Volatilidad ATR: ${atr:.2f}"
        )
    elif last_close < range_low:
        send_telegram(
            f"🔴 SEÑAL VENTA ORO (XAUUSDm)\n"
            f"Acción: SELL al precio actual de MT5\n"
            f"Stop Loss: +${SL_DOLLARS:.2f} (650 pts)\n"
            f"Take Profit: -${TP_DOLLARS:.2f} (1300 pts)\n"
            f"Volatilidad ATR: ${atr:.2f}"
        )

if __name__ == "__main__":
    check_signal()
