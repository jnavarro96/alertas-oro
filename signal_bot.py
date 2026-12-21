import os
import requests
import yfinance as yf
import pandas as pd

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

LOOKBACK_BARS = 5
MIN_ATR = 0.55

def send_telegram(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": text}, timeout=10)

def check_signal():
    df = yf.download("GC=F", period="5d", interval="5m", progress=False)
    if df is None or len(df) < 20:
        send_telegram("⚠️ Prueba: No se recibieron suficientes velas de GC=F.")
        return

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    high_low = df["High"] - df["Low"]
    high_close = (df["High"] - df["Close"].shift()).abs()
    low_close = (df["Low"] - df["Close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = float(tr.rolling(14).mean().iloc[-2])

    prev_bars = df.iloc[-(LOOKBACK_BARS + 2):-2]
    range_high = float(prev_bars["High"].max())
    range_low = float(prev_bars["Low"].min())
    last_close = float(df["Close"].iloc[-2])

    en_ruptura = (atr >= MIN_ATR) and (last_close > range_high or last_close < range_low)

    send_telegram(
        f"✅ PRUEBA LECTURA ORO (GC=F)\n"
        f"Último cierre M5: {last_close:.2f}\n"
        f"Rango 5 velas: {range_low:.2f} - {range_high:.2f}\n"
        f"ATR(14): ${atr:.2f} (Mínimo: ${MIN_ATR:.2f})\n"
        f"Estado: {'Ruptura activa' if en_ruptura else 'Sin ruptura (en espera)'}"
    )

if __name__ == "__main__":
    check_signal()
