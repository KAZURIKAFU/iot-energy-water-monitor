import pandas as pd

PATH = r"D:\iot-energy-water-monitor\data\water_meter.csv"
OUT  = r"D:\iot-energy-water-monitor\data\water_per_minute.csv"

raw = pd.read_csv(PATH, header=None, names=["meter", "ts", "pulse"], na_values=[r"\N"])
clean = raw[
    raw["meter"].isin([1, 2])
    & raw["ts"].between(1.36e9, 1.38e9)
    & raw["pulse"].isin([0, 1])
].copy()
clean["time"] = pd.to_datetime(clean["ts"], unit="s")

flow = clean[clean["pulse"] == 1]

per_minute = {}
for m in [1, 2]:
    per_minute[f"water_meter_{m}"] = (
        flow[flow["meter"] == m].set_index("time").resample("1min").size()
    )

water = pd.DataFrame(per_minute).fillna(0).astype(int)
water.index.name = "time"

# 4. Save the small cached file (~90k rows instead of 32M).
water.to_csv(OUT)
print("saved", len(water), "rows to:", OUT)
print("\nhead:")
print(water.head())
print("\nbusiest water minutes:")
print(water.sum(axis=1).sort_values(ascending=False).head())