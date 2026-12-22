"""Train the WattWise model, save it, and test it with faults we add ourselves."""
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from anomaly_detection import detect

if os.path.exists("bdg2_sample.csv"):
    data, split = pd.read_csv("bdg2_sample.csv"), "2017-01-01"
    print("Using real BDG2 data")
else:
    t = pd.date_range("2026-01-01", "2026-04-15 23:00", freq="h")
    rng = np.random.default_rng(1)
    use = np.where((t.hour >= 8) & (t.hour < 18), 90, 30) + rng.normal(0, 2, len(t))
    data, split = pd.DataFrame({"timestamp": t, "building_id": "Lab Block", "energy_kwh": use}), "2026-03-01"
    print("Using SIMULATED data")
data["timestamp"] = pd.to_datetime(data["timestamp"])

# 1. Train on the earlier period only
train = data[data.timestamp < split].dropna().copy()
train["hour"] = train.timestamp.dt.hour
train["is_weekend"] = train.timestamp.dt.dayofweek >= 5
normal = train.groupby(["building_id", "hour", "is_weekend"])["energy_kwh"].median()
forests = {b: IsolationForest(random_state=42).fit(g[["energy_kwh", "hour", "is_weekend"]])
           for b, g in train.groupby("building_id")}
joblib.dump({"normal": normal, "forests": forests}, "model.joblib")
print(f"Trained on {len(train)} readings. Saved model.joblib")

# 2. Test: double 20 random later readings and see if they are caught
test = data.copy()
later = test.index[(test.timestamp >= split) & test.energy_kwh.notna()]
picked = test.loc[later].sample(20, random_state=7)
test.loc[picked.index, "energy_kwh"] *= 2
result = detect(test, split)
keys = ["building_id", "timestamp"]
checked = result.merge(picked[keys].assign(added=True), on=keys, how="left")
added = checked.added.notna()
print(f"Added faults caught: {(added & checked.is_anomaly).sum()} of 20")
print(f"Other hours flagged: {(~added & checked.is_anomaly).sum()} of {(~added).sum()}")
