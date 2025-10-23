import pandas as pd
import numpy as np
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict
from .market import ohlcv, rsi

router = APIRouter()

def _prep_features(candles):
    df = pd.DataFrame(candles)
    df["ret1"] = df["close"].pct_change(1)
    df["ret5"] = df["close"].pct_change(5)
    df["ret20"] = df["close"].pct_change(20)
    df["mom"] = df["close"] / df["close"].shift(10) - 1.0
    df["rsi"] = rsi(df["close"], 14)
    df = df.dropna().reset_index(drop=True)
    return df

def _direction_prob(value, scale=5.0):
    # squashed probability from a signal value
    return float(1.0 / (1.0 + np.exp(-scale * value)))

@router.get("/predict")
async def predict(symbol: str, interval: str = "1day"):
    # naive baseline: momentum & RSI heuristic -> direction probs for horizons
    data = await ohlcv(symbol=symbol, interval=interval, outputsize=400)
    feats = _prep_features(data["candles"])
    if feats.empty:
        raise HTTPException(status_code=400, detail="Not enough data")
    x = feats.iloc[-1]
    signal_short = 0.5 * x["mom"] + 0.5 * ((50 - abs(50 - x["rsi"])) / 50 - 0.5)
    signal_mid = 0.7 * x["ret5"] + 0.3 * x["mom"]
    signal_long = x["ret20"]
    out = {
        "symbol": symbol,
        "interval": interval,
        "probs": {
            "1d_up": _direction_prob(signal_short),
            "5d_up": _direction_prob(signal_mid),
            "20d_up": _direction_prob(signal_long),
            "60d_up": _direction_prob(signal_long * 0.7 + signal_mid * 0.3),
        },
        "signals": {
            "momentum_10": float(x["mom"]),
            "rsi_14": float(x["rsi"]),
            "ret5": float(x["ret5"]),
            "ret20": float(x["ret20"]),
        }
    }
    return out
