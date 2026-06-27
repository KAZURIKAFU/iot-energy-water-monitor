import pandas as pd

PATH = r"D:\iot-energy-water-monitor\data\water_meter.csv"

# 3 columns, no header. \N (MySQL null) becomes NaN so columns stay numeric.
raw = pd.read_csv(PATH, header=None, names=["meter", "ts", "pulse"], na_values=[r"\N"])
print("total rows in file:", len(raw))

# Keep only valid pulse rows: meter is 1 or 2, ts is a real 2013 unix time, pulse is 0 or 1.
clean = raw[
    raw["meter"].isin([1, 2])
    & raw["ts"].between(1.36e9, 1.38e9)
    & raw["pulse"].isin([0, 1])
].copy()

print("clean pulse rows:", len(clean))
print("\nrows per water meter:")
print(clean["meter"].value_counts())

clean["time"] = pd.to_datetime(clean["ts"], unit="s")
print("\ntime range:", clean["time"].min(), "->", clean["time"].max())

print("\nactual flow pulses (value=1) per meter:")
print(clean[clean["pulse"] == 1].groupby("meter").size())