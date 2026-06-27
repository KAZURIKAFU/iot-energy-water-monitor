import pandas as pd
from loader import load_meter

OUT = r"D:\iot-energy-water-monitor\data\anomalies.csv"

m1 = load_meter(1)["active_power"].clip(lower=0).resample("1min").mean()
m2 = load_meter(2)["active_power"].clip(lower=0).resample("1min").mean()
power = m1.add(m2, fill_value=0).dropna()

df = power.to_frame(name="power_W")
df["hour"] = df.index.hour

stats = df.groupby("hour")["power_W"].agg(["mean", "std"])
df = df.join(stats, on="hour")

df["z"] = (df["power_W"] - df["mean"]) / df["std"]

anomalies = df[df["z"] > 4].copy()

print(f"minutes analysed: {len(df):,}")
print(f"anomalies flagged (>4 sigma above hourly norm): {len(anomalies):,}  "
      f"({100*len(anomalies)/len(df):.2f}% of the time)\n")

print("10 most extreme anomalies:")
print(anomalies.nlargest(10, "z")[["power_W", "mean", "z"]].round(1).to_string())

anomalies[["power_W", "hour", "mean", "z"]].to_csv(OUT)
print(f"\nsaved {len(anomalies)} anomalies -> {OUT}")