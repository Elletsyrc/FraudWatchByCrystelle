"""Synthetic card transactions with fewer than 1% fraud."""
import numpy as np
import pandas as pd

FEATURES = ["amount", "hour", "distance_km", "txns_24h", "merchant_risk", "is_online"]


def make_transactions(rows=20000, fraud_rate=0.008, seed=42):
    rng = np.random.default_rng(seed)
    n_fraud = int(rows * fraud_rate)

    def group(n, amount, hours, distance, txns, risk, online):
        return pd.DataFrame({
            "amount": rng.lognormal(amount, 1.0, n).round(2),
            "hour": rng.normal(*hours, n).astype(int) % 24,
            "distance_km": rng.exponential(distance, n).round(1),
            "txns_24h": rng.poisson(txns, n),
            "merchant_risk": rng.beta(*risk, n).round(2),
            "is_online": rng.binomial(1, online, n),
        })

    normal = group(rows - n_fraud, 3.5, (14, 4), 12, 2, (2, 6), 0.35).assign(is_fraud=0)
    fraud = group(n_fraud, 4.9, (2, 5), 80, 5, (4, 3), 0.75).assign(is_fraud=1)
    df = pd.concat([normal, fraud]).sample(frac=1, random_state=seed).reset_index(drop=True)
    # Made-up locations for the map; the model never uses them
    cities = np.array([(14.6, 121.0), (1.35, 103.8), (35.7, 139.7), (25.2, 55.3),
                       (51.5, -0.1), (40.7, -74.0), (-33.9, 151.2), (-23.6, -46.6)])
    df[["lat", "lon"]] = cities[rng.integers(0, len(cities), len(df))]
    return df


if __name__ == "__main__":
    make_transactions(2000, seed=7).to_csv("sample_transactions.csv", index=False)
    print("Wrote sample_transactions.csv (2000 rows, 16 frauds)")
