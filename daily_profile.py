import pandas as pd

df = pd.read_csv(
    r"D:\iot-energy-water-monitor\data\combined_per_minute.csv",
    index_col="time", parse_dates=["time"],
)
df["hour"] = df.index.hour
profile = df.groupby("hour")[["power_W", "water_pulses"]].mean()
print(profile.round(1))

corr = profile["power_W"].corr(profile["water_pulses"])
print(f"\ncorrelation of daily profiles (hour-of-day): {corr:.3f}")