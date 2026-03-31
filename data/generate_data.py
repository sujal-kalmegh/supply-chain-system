"""
generate_data.py
----------------
Programmatically generates a synthetic supply chain dataset (1500 rows)
with realistic patterns, derived features, and a binary risk label.
"""

import os
import numpy as np
import pandas as pd

# ── Reproducibility ──────────────────────────────────────────────────────────
SEED = 42
rng  = np.random.default_rng(SEED)

N = 1500  # number of rows

def generate_dataset(n: int = N) -> pd.DataFrame:
    """Generate synthetic supply chain dataset with realistic correlations."""

    # ── Raw features ─────────────────────────────────────────────────────────
    competitor_price_index = rng.uniform(0.5, 1.5, n)   # external pressure
    economic_index         = rng.uniform(0.5, 1.5, n)   # macro health

    # Realistic pattern: higher competitor price → more of our sales
    #                    lower economic index    → fewer sales units
    base_units = (
        300                                    # baseline
        + 200 * (competitor_price_index - 1.0) # competitor price lift
        + 250 * (economic_index        - 1.0)  # economic multiplier
        + rng.normal(0, 40, n)                  # noise
    )
    sales_units = np.clip(base_units, 50, 1000).astype(int)

    # Revenue correlates with units but has independent volatility
    unit_price    = rng.uniform(80, 200, n)
    base_revenue  = sales_units * unit_price
    noise_revenue = rng.normal(0, 5000, n)
    sales_revenue = np.clip(base_revenue + noise_revenue, 10_000, 100_000)

    df = pd.DataFrame({
        "competitor_price_index": competitor_price_index,
        "economic_index":         economic_index,
        "sales_revenue":          sales_revenue,
        "sales_units":            sales_units,
    })

    # ── Derived / rolling statistical features ────────────────────────────────
    window = 30  # rolling window for mean/std

    df["sales_mean"] = df["sales_units"].rolling(window, min_periods=1).mean()
    df["sales_std"]  = df["sales_units"].rolling(window, min_periods=1).std().fillna(1)
    df["z_score"]    = (df["sales_units"] - df["sales_mean"]) / df["sales_std"]

    df["rev_mean"]   = df["sales_revenue"].rolling(window, min_periods=1).mean()
    df["rev_std"]    = df["sales_revenue"].rolling(window, min_periods=1).std().fillna(1)
    df["rev_z"]      = (df["sales_revenue"] - df["rev_mean"]) / df["rev_std"]

    # ── Risk label ────────────────────────────────────────────────────────────
    # High Risk (1) if any of:
    #   • sales_units below 20th-percentile threshold (low demand)
    #   • revenue z-score is extreme (high volatility)
    #   • sales z-score is abnormal
    low_sales_thresh   = np.percentile(df["sales_units"], 20)
    high_rev_fluct     = df["rev_z"].abs() > 1.8
    abnormal_z         = df["z_score"].abs()  > 2.0
    low_sales          = df["sales_units"] < low_sales_thresh

    df["risk"] = ((low_sales | high_rev_fluct | abnormal_z)).astype(int)

    print(f"[generate_data] Rows: {len(df)}")
    print(f"[generate_data] Risk distribution:\n{df['risk'].value_counts()}")
    return df


def main():
    os.makedirs("data", exist_ok=True)
    df = generate_dataset()
    out = "data/supply_chain_data.csv"
    df.to_csv(out, index=False)
    print(f"[generate_data] Dataset saved → {out}")


if __name__ == "__main__":
    main()