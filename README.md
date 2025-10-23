# InciteAI-style Trading App (MVP)

This is a minimal, **runnable** MVP that mirrors an InciteAI-style workflow: real-time market data -> technical & news & X/Twitter sentiment -> LLM agent -> short/long horizon views.

> ⚠️ This repo is **for development/demo**. If you deploy publicly, ensure you have proper **data redistribution licenses** (e.g., Borsa Istanbul real-time display requires licensing), and comply with API Terms of Service.

## What’s inside
- **backend/** (FastAPI)
  - `/predict` — naive price-direction probabilities for multiple horizons (1/5/20/60 days) using momentum & RSI features.
  - `/ohlcv` — fetch OHLCV via Twelve Data.
  - `/ta` — compute basic indicators (SMA, EMA, RSI) from OHLCV.
  - `/news` — Tiingo News API wrapper (fallback mock if no key).
  - `/tweets` — X API v2 recent search (fallback mock if no key).
  - `/agent` — OpenAI LLM agent that calls tools (`ohlcv`, `ta`, `news`, `tweets`) and synthesizes a view.
- **frontend/** (pure HTML)
  - `index.html` — TradingView advanced chart embed + buttons to call backend and render JSON responses on page.

## Quick start
1) **Python 3.10+** recommended.
2) `cd backend` then:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # fill API keys
uvicorn app:app --reload --port 8000
```
3) Open `frontend/index.html` in your browser (or serve it with any static server).  
   The page expects backend at `http://localhost:8000`.

## .env variables
```
OPENAI_API_KEY=sk-...
TWELVE_DATA_API_KEY=td_...
TIINGO_API_KEY=...
X_BEARER_TOKEN=...
SEC_USER_AGENT=your_email@example.com
```

- **Twelve Data**: for global coverage + BIST (`SYMBOL:BIST`) — e.g., `THYAO:BIST`.
- **Tiingo News**: US equities news API.
- **X API v2**: recent search for sentiment (paid tiers; see docs).
- **SEC**: for EDGAR requests, set a User-Agent email.

## Notes
- This MVP uses simple features (SMA, RSI, momentum) for a naive baseline. Replace with your models (TFT/LSTM/GBM).
- All endpoints avoid heavy dependencies so it boots fast.
- For production: add caching (Redis), rate limiting, auth, and persistent DB (TimescaleDB + pgvector) for history & embeddings.

## License
MIT (for the code here). **Data and third-party APIs follow their own licenses/ToS.**
