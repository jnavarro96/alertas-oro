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
    df = yf.download("GC=F", period="1d", interval="5m", progress=False)
    if df is None or len(df) < 20:
        return

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    high_low = df["High"] - df["Low"]
    high_close = (df["High"] - df["Close"].shift()).abs()
    low_close = (df["Low"] - df["Close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = tr.rolling(14).mean().iloc[-2]

    if pd.isna(atr) or atr < MIN_ATR:
        return

    prev_bars = df.iloc[-(LOOKBACK_BARS + 2):-2]
    range_high = prev_bars["High"].max()
    range_low = prev_bars["Low"].min()
    last_close = float(df["Close"].iloc[-2])

    if last_close > range_high:
        sl = round(last_close - SL_DOLLARS, 2)
        tp = round(last_close + TP_DOLLARS, 2)
        send_telegram(
            f"SEÑAL COMPRA ORO (XAUUSD)\n"
            f"Entrada aprox: {last_close:.2f}\n"
            f"Stop Loss: {sl:.2f}\n"
            f"Take Profit: {tp:.2f}\n"
            f"ATR: ${atr:.2f}"
        )
    elif last_close < range_low:
        sl = round(last_close + SL_DOLLARS, 2)
        tp = round(last_close - TP_DOLLARS, 2)
        send_telegram(
            f"SEÑAL VENTA ORO (XAUUSD)\n"
            f"Entrada aprox: {last_close:.2f}\n"
            f"Stop Loss: {sl:.2f}\n"
            f"Take Profit: {tp:.2f}\n"
            f"ATR: ${atr:.2f}"
        )

if __name__ == "__main__":
    check_signal()
