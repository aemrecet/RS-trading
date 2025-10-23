import os, datetime as dt
from fastapi import APIRouter, HTTPException
from typing import Optional
import httpx
from dotenv import load_dotenv

load_dotenv()
router = APIRouter()

TIINGO_KEY = os.getenv("TIINGO_API_KEY")
X_BEARER = os.getenv("X_BEARER_TOKEN")

@router.get("/news")
async def news(symbol: str, limit: int = 10):
    if not TIINGO_KEY:
        # Fallback sample to keep MVP usable
        return {"symbol": symbol, "items": [{"title":"(mock) Provide TIINGO_API_KEY for real news", "url":"#", "published":"now"}]}
    base = "https://api.tiingo.com/tiingo/news"
    params = {"tickers": symbol.split(":")[0], "limit": limit, "token": TIINGO_KEY}
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(base, params=params)
        j = r.json()
    items = [{"title": x.get("title"), "url": x.get("url"), "published": x.get("publishedDate")} for x in j]
    return {"symbol": symbol, "items": items}

@router.get("/tweets")
async def tweets(symbol: str, limit: int = 20):
    if not X_BEARER:
        return {"symbol": symbol, "items": [{"text": "(mock) Provide X_BEARER_TOKEN for real tweets"}]}
    # Basic recent search v2
    query = f"({symbol.split(':')[0]}) (lang:en OR lang:tr) -is:retweet"
    url = "https://api.x.com/2/tweets/search/recent"
    headers = {"Authorization": f"Bearer {X_BEARER}"}
    params = {"query": query, "max_results": min(limit, 100), "tweet.fields":"created_at,lang,public_metrics"}
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url, headers=headers, params=params)
        j = r.json()
    data = j.get("data", [])
    items = [{"text": d.get("text"), "created_at": d.get("created_at"), "meta": d.get("public_metrics",{})} for d in data]
    return {"symbol": symbol, "items": items}
