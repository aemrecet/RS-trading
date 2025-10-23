from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from routers import market, predict, agent, intel

app = FastAPI(title="InciteAI-style Trading App (MVP)")

# CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

# Routers
app.include_router(market.router, prefix="")
app.include_router(predict.router, prefix="")
app.include_router(agent.router, prefix="")
app.include_router(intel.router, prefix="")
