import os, math, time
import pandas as pd
import numpy as np
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import httpx
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

TWELVE_API = "https://api.twelvedata.com/time_series"
TWELVE_KEY = os.getenv("TWELVE_DATA_API_KEY")

def _to_tv(df: pd.DataFrame):
    # Convert pandas DataFrame to TradingView-style list of candles
    out = []
    for _, r in df.iterrows():
        out.append({
            "time": int(pd.Timestamp(r["datetime"]).timestamp()),
            "open": float(r["open"]),
            "high": float(r["high"]),
            "low": float(r["low"]),
            "close": float(r["close"]),
            "volume": float(r.get("volume", 0.0)),
        })
    return out

@router.get("/ohlcv")
async def ohlcv(symbol: str = Query(..., description="e.g., THYAO:BIST or AAPL"),
                interval: str = Query("15min", description="1min,5min,15min,30min,1h,4h,1day"),
                outputsize: int = Query(500, le=5000)):
    if not TWELVE_KEY:
        raise HTTPException(status_code=400, detail="TWELVE_DATA_API_KEY missing in .env")
    params = {
        "symbol": symbol,
        "interval": interval,
        "outputsize": outputsize,
        "apikey": TWELVE_KEY,
        "format": "JSON",
        "order": "ASC",
    }
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(TWELVE_API, params=params)
        j = r.json()
    if "values" not in j:
        raise HTTPException(status_code=502, detail=f"Twelve Data error: {j}")
    df = pd.DataFrame(j["values"])
    # Ensure types
    for c in ["open","high","low","close","volume"]:
        if c in df.columns:
            df[c] = df[c].astype(float)
    return {"symbol": symbol, "interval": interval, "candles": _to_tv(df.sort_values("datetime"))}

def rsi(series: pd.Series, period: int = 14):
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    ma_up = up.ewm(com=period-1, adjust=False).mean()
    ma_down = down.ewm(com=period-1, adjust=False).mean()
    rs = ma_up / (ma_down + 1e-9)
    return 100 - (100 / (1 + rs))

@router.get("/ta")
async def ta(symbol: str,
             interval: str = "1day",
             outputsize: int = 300,
             sma: int = 20,
             ema: int = 20,
             rsi_period: int = 14):
    # Fetch candles
    from .market import ohlcv as fetch_ohlcv  # same module
    data = await ohlcv(symbol=symbol, interval=interval, outputsize=outputsize)
    df = pd.DataFrame(data["candles"])
    df["close"] = df["close"].astype(float)
    df["sma"] = df["close"].rolling(sma).mean()
    df["ema"] = df["close"].ewm(span=ema, adjust=False).mean()
    df["rsi"] = rsi(df["close"], rsi_period)
    # return tail for speed
    tail = df.tail(200).reset_index(drop=True)
    return {"symbol": symbol, "interval": interval, "ta": tail.to_dict(orient="records")}
