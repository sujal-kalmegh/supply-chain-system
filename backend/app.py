"""
backend/app.py
--------------
FastAPI application exposing:
  POST /predict        – full ML + blockchain pipeline
  GET  /chain          – full blockchain ledger
  GET  /chain/validate – chain integrity check
  GET  /health         – liveness probe
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.services.prediction_service import run_prediction_pipeline
from blockchain.blockchain import get_blockchain

app = FastAPI(
    title="Supply Chain Risk Prediction API",
    description="ML risk prediction with blockchain-anchored audit trail",
    version="1.0.0",
)

# ── CORS (allow React dev server) ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response schemas ────────────────────────────────────────────────

class PredictRequest(BaseModel):
    competitor_price_index: float = Field(..., ge=0.5, le=1.5, example=1.3)
    economic_index:         float = Field(..., ge=0.5, le=1.5, example=0.6)
    sales_revenue:          float = Field(..., ge=10_000, le=100_000, example=25000)
    sales_units:            int   = Field(..., ge=50, le=1000, example=80)


class PredictResponse(BaseModel):
    prediction: dict
    blockchain: dict


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict_endpoint(body: PredictRequest):
    try:
        result = run_prediction_pipeline(body.model_dump())
        return result
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=503,
            detail=f"Model not found – run training first. ({e})"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/chain")
def get_chain():
    bc = get_blockchain()
    return {"length": len(bc.chain), "chain": bc.to_list()}


@app.get("/chain/validate")
def validate_chain():
    bc    = get_blockchain()
    valid = bc.is_valid()
    return {"valid": valid, "length": len(bc.chain)}


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)