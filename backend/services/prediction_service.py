"""
backend/services/prediction_service.py
---------------------------------------
Orchestrates: ML prediction → hashing → blockchain storage.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from ml.predict import predict
from blockchain.blockchain import get_blockchain


def run_prediction_pipeline(raw_input: dict) -> dict:
    """
    Full pipeline:
      1. ML prediction + SHA-256 hash
      2. Store hash on blockchain (with PBFT consensus)
      3. Return combined response
    """
    # Step 1 – ML
    ml_output = predict(raw_input)

    # Step 2 – Blockchain
    bc     = get_blockchain()
    bc_result = bc.add_block({
        "prediction_hash": ml_output["hash"],
        "risk_level":      ml_output["risk_level"],
        "anomaly_status":  ml_output["anomaly_status"],
        "timestamp":       ml_output["timestamp"],
    })

    # Step 3 – Compose final response
    return {
        "prediction": ml_output,
        "blockchain": {
            "status":      bc_result["status"],
            "block_index": bc_result["block"]["index"],
            "block_hash":  bc_result["block"]["hash"],
            "consensus":   bc_result["consensus"],
        },
    }