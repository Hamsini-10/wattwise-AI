"""Put BDG2's electricity.csv next to this file, then run: python prepare_bdg2.py"""
import pandas as pd

wide = pd.read_csv("electricity.csv")
cols = [c for c in wide.columns if "_education_" in c]        # college/school buildings
best = wide[cols].notna().sum().sort_values(ascending=False).head(3).index.tolist()
out = wide.melt(id_vars="timestamp", value_vars=best,
                var_name="building_id", value_name="energy_kwh").dropna()
out.to_csv("bdg2_sample.csv", index=False)
print("Saved bdg2_sample.csv with:", best)
