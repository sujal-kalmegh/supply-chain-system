"""
predict.py
----------
Loads trained models and runs a complete prediction pipeline:
  raw input → feature engineering → scale → RF classify → IsoForest anomaly
"""

import hashlib
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import joblib
import numpy as np
import pandas as pd

from ml.preprocess import engineer_single_row, load_scaler, load_schema

RF_MODEL_PATH  = "models/rf_model.pkl"
ISO_MODEL_PATH = "models/isolation_model.pkl"


def _load_models():
    rf_bundle  = joblib.load(RF_MODEL_PATH)
    iso_bundle = joblib.load(ISO_MODEL_PATH)
    return rf_bundle["model"], rf_bundle["version"], iso_bundle["model"], iso_bundle["version"]


def _hash_output(data: dict) -> str:
    """SHA-256 hash of the canonical JSON representation of the output."""
    canonical = json.dumps(data, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode()).hexdigest()


def predict(raw_input: dict) -> dict:
    """
    Parameters
    ----------
    raw_input : dict with keys:
        competitor_price_index, economic_index, sales_revenue, sales_units

    Returns
    -------
    dict – standardised AI output (risk_level, confidence, anomaly_status,
           timestamp, model_version, hash)
    """
    # ── 1. Feature engineering ────────────────────────────────────────────────
    enriched = engineer_single_row(raw_input)
    feature_cols = load_schema()
    row_df = pd.DataFrame([enriched])[feature_cols]

    # ── 2. Scale ──────────────────────────────────────────────────────────────
    scaler = load_scaler()
    X_sc   = pd.DataFrame(scaler.transform(row_df), columns=feature_cols)

    # ── 3. Load models ────────────────────────────────────────────────────────
    rf, rf_ver, iso, iso_ver = _load_models()

    # ── 4. Risk classification ────────────────────────────────────────────────
    risk_proba  = rf.predict_proba(X_sc)[0]   # [P(Low), P(High)]
    risk_label  = int(rf.predict(X_sc)[0])
    confidence  = float(round(risk_proba[risk_label], 4))
    risk_level  = "High" if risk_label == 1 else "Low"

    # ── 5. Anomaly detection ──────────────────────────────────────────────────
    iso_pred      = iso.predict(X_sc)[0]       # -1 = anomaly, 1 = normal
    anomaly_score = float(round(iso.score_samples(X_sc)[0], 4))
    anomaly_status = "Detected" if iso_pred == -1 else "Normal"

    # ── 6. Compose output ─────────────────────────────────────────────────────
    output = {
        "risk_level":     risk_level,
        "confidence":     confidence,
        "anomaly_status": anomaly_status,
        "anomaly_score":  anomaly_score,
        "timestamp":      datetime.now(timezone.utc).isoformat(),
        "model_version":  f"RF-{rf_ver} | ISO-{iso_ver}",
    }

    # ── 7. SHA-256 hash ───────────────────────────────────────────────────────
    output["hash"] = _hash_output(output)

    return output


# ── CLI quick-test ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    sample = {
        "competitor_price_index": 1.3,
        "economic_index":         0.6,
        "sales_revenue":          25000.0,
        "sales_units":            80,
    }
    result = predict(sample)
    print(json.dumps(result, indent=2))