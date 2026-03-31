"""
train_isolation.py
------------------
Trains an IsolationForest for anomaly detection on the supply chain features.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import joblib
from sklearn.ensemble import IsolationForest

from ml.preprocess import preprocess

MODEL_PATH    = "models/isolation_model.pkl"
MODEL_VERSION = "1.0.0"


def train():
    print("[train_isolation] Starting Isolation Forest training …")
    X, _, _ = preprocess(save=False)   # scaler already saved by train_rf

    iso = IsolationForest(
        n_estimators=200,
        contamination=0.15,   # expect ~15 % anomalies in supply chain data
        random_state=42,
        n_jobs=-1,
    )
    iso.fit(X)

    # Quick sanity check
    preds  = iso.predict(X)
    n_anom = (preds == -1).sum()
    print(f"[train_isolation] Anomalies flagged on training set: {n_anom}/{len(X)}")

    os.makedirs("models", exist_ok=True)
    joblib.dump({"model": iso, "version": MODEL_VERSION}, MODEL_PATH)
    print(f"[train_isolation] Model saved → {MODEL_PATH}")


if __name__ == "__main__":
    train()