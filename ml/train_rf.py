"""
train_rf.py
-----------
Trains a RandomForestClassifier on the preprocessed dataset and saves the model.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

from ml.preprocess import preprocess

MODEL_PATH   = "models/rf_model.pkl"
MODEL_VERSION = "1.0.0"


def train():
    print("[train_rf] Starting Random Forest training …")
    X, y, _ = preprocess(save=True)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=5,
        class_weight="balanced",   # handles imbalanced risk labels
        random_state=42,
        n_jobs=-1,
    )
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    print("[train_rf] Classification Report:")
    print(classification_report(y_test, y_pred, target_names=["Low Risk", "High Risk"]))

    os.makedirs("models", exist_ok=True)
    joblib.dump({"model": clf, "version": MODEL_VERSION}, MODEL_PATH)
    print(f"[train_rf] Model saved → {MODEL_PATH}")


if __name__ == "__main__":
    train()