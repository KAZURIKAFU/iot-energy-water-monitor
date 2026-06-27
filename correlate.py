import pandas as pd
from loader import load_meter

WATER = r"D:\iot-energy-water-monitor\data\water_per_minute.csv"
OUT   = r"D:\iot-energy-water-monitor\data\combined_per_minute.csv"

m1 = load_meter(1)["active_power"].clip(lower=0).resample("1min").mean()
m2 = load_meter(2)["active_power"].clip(lower=0).resample("1min").mean()
power = m1.add(m2, fill_value=0)
power.name = "power_W"

water = pd.read_csv(WATER, index_col="time", parse_dates=["time"])
water_total = water.sum(axis=1)
water_total.name = "water_pulses"

combined = pd.concat([power, water_total], axis=1, join="inner").dropna()
combined.to_csv(OUT)
print("aligned minutes:", len(combined))

corr_min = combined["power_W"].corr(combined["water_pulses"])
print(f"correlation (per-minute): {corr_min:.3f}")

hourly = combined.resample("1h").mean()
corr_hr = hourly["power_W"].corr(hourly["water_pulses"])
print(f"correlation (hourly):     {corr_hr:.3f}")

print("\nsample of the aligned data:")
print(combined.head())