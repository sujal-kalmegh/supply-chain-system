"""
preprocess.py
-------------
Loads the raw CSV, engineers features, scales them, and persists the
scaler + feature schema so prediction time is consistent.
"""

import json
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

# ── Paths ─────────────────────────────────────────────────────────────────────
DATA_PATH    = "data/supply_chain_data.csv"
SCALER_PATH  = "models/scaler.pkl"
SCHEMA_PATH  = "models/feature_schema.json"
OUTPUT_PATH  = "data/processed_data.csv"

# Ordered list of features fed to the models – SINGLE SOURCE OF TRUTH
FEATURE_COLS = [
    "competitor_price_index",
    "economic_index",
    "sales_revenue",
    "sales_units",
    "sales_mean",
    "sales_std",
    "z_score",
    "rev_mean",
    "rev_std",
    "rev_z",
]


def load_raw(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"[preprocess] Loaded {len(df)} rows from {path}")
    return df


def engineer_features(df: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    """
    Re-compute derived features so the pipeline is self-contained.
    Safe to call on both training data and single-row prediction payloads.
    """
    df = df.copy()

    # Rolling stats – for a single row rolling returns itself
    df["sales_mean"] = df["sales_units"].rolling(window, min_periods=1).mean()
    df["sales_std"]  = df["sales_units"].rolling(window, min_periods=1).std().fillna(1)
    df["z_score"]    = (df["sales_units"] - df["sales_mean"]) / df["sales_std"]

    df["rev_mean"]   = df["sales_revenue"].rolling(window, min_periods=1).mean()
    df["rev_std"]    = df["sales_revenue"].rolling(window, min_periods=1).std().fillna(1)
    df["rev_z"]      = (df["sales_revenue"] - df["rev_mean"]) / df["rev_std"]

    return df


def engineer_single_row(row: dict) -> dict:
    """
    Feature engineering for a single prediction request.
    Uses the scalar values directly (no rolling window available).
    """
    su = float(row["sales_units"])
    sr = float(row["sales_revenue"])

    row = dict(row)
    row["sales_mean"] = su           # best estimate without history
    row["sales_std"]  = 1.0
    row["z_score"]    = 0.0
    row["rev_mean"]   = sr
    row["rev_std"]    = 1.0
    row["rev_z"]      = 0.0
    return row


def fit_scaler(X: pd.DataFrame) -> StandardScaler:
    scaler = StandardScaler()
    scaler.fit(X)
    return scaler


def save_artifacts(scaler: StandardScaler):
    os.makedirs("models", exist_ok=True)
    joblib.dump(scaler, SCALER_PATH)
    with open(SCHEMA_PATH, "w") as f:
        json.dump({"features": FEATURE_COLS}, f, indent=2)
    print(f"[preprocess] Scaler  → {SCALER_PATH}")
    print(f"[preprocess] Schema  → {SCHEMA_PATH}")


def load_scaler() -> StandardScaler:
    return joblib.load(SCALER_PATH)


def load_schema() -> list:
    with open(SCHEMA_PATH) as f:
        return json.load(f)["features"]


def preprocess(save: bool = True):
    df     = load_raw()
    df     = engineer_features(df)
    X      = df[FEATURE_COLS]
    y      = df["risk"]
    scaler = fit_scaler(X)
    X_sc   = pd.DataFrame(scaler.transform(X), columns=FEATURE_COLS)

    if save:
        save_artifacts(scaler)
        processed = X_sc.copy()
        processed["risk"] = y.values
        processed.to_csv(OUTPUT_PATH, index=False)
        print(f"[preprocess] Processed data → {OUTPUT_PATH}")

    return X_sc, y, scaler


if __name__ == "__main__":
    preprocess()