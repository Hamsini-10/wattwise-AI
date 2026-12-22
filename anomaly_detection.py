"""WattWise detection. Input columns: timestamp, building_id, energy_kwh (hourly)."""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

KEYS = ["building_id", "hour", "is_weekend"]

def _features(df):
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["hour"] = df["timestamp"].dt.hour
    df["is_weekend"] = df["timestamp"].dt.dayofweek >= 5
    return df

def detect(df, train_end, threshold=0.30):
    """Learn 'normal' before train_end, then score readings from train_end on.
    threshold: fraction above expected that counts as an anomaly (0.30 = 30%).
    Missing or negative readings are dropped."""
    df = _features(df).dropna(subset=["timestamp", "building_id", "energy_kwh"])
    df = df[df["energy_kwh"] >= 0]
    cut = pd.Timestamp(train_end)
    train, test = df[df["timestamp"] < cut], df[df["timestamp"] >= cut]
    if train.empty or test.empty:
        raise ValueError("Need readings both before and after train_end")

    base = train.groupby(KEYS)["energy_kwh"].median().rename("expected_kwh").reset_index()
    train, test = train.merge(base, on=KEYS), test.merge(base, on=KEYS)

    results = []
    for building, part in test.groupby("building_id"):
        hist = train[train["building_id"] == building]
        cols = ["energy_kwh", "expected_kwh", "hour", "is_weekend"]
        forest = IsolationForest(random_state=42).fit(hist[cols])
        part = part.copy()
        part["anomaly_score"] = -forest.score_samples(part[cols])  # higher = more unusual
        results.append(part)
    out = pd.concat(results, ignore_index=True)

    diff = out["energy_kwh"] - out["expected_kwh"]
    ratio = diff / out["expected_kwh"].replace(0, np.nan)
    out["excess_kwh"] = diff.clip(lower=0)
    out["is_anomaly"] = ratio > threshold
    out["severity"] = np.select(
        [out["is_anomaly"] & (ratio > 1.0), out["is_anomaly"] & (ratio > 0.6), out["is_anomaly"]],
        ["High", "Medium", "Low"], default="Normal")
    return out[["timestamp", "building_id", "energy_kwh", "expected_kwh", "excess_kwh",
                "anomaly_score", "is_anomaly", "severity"]].sort_values(["building_id", "timestamp"])
