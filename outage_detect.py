import pandas as pd
from loader import load_meter

OUT = r"D:\iot-energy-water-monitor\data\outages.csv"

m1 = load_meter(1)["active_power"].clip(lower=0).resample("1min").mean()
m2 = load_meter(2)["active_power"].clip(lower=0).resample("1min").mean()
power = m1.add(m2, fill_value=0)

full = power.reindex(pd.date_range(power.index.min(), power.index.max(), freq="1min"))

off = full.isna() | (full < 10)

run_id = (off != off.shift()).cumsum()
outages = []
for _, grp in off.groupby(run_id):
    if grp.iloc[0] and len(grp) >= 5:
        outages.append((grp.index[0], grp.index[-1], len(grp)))

out = pd.DataFrame(outages, columns=["start", "end", "minutes"])
total_hours = out["minutes"].sum() / 60
span_days = (full.index.max() - full.index.min()).days

print(f"outages detected (>=5 min): {len(out)}")
print(f"total offline: {total_hours:.1f} hours over {span_days} days "
      f"({total_hours/span_days:.1f} hrs/day avg)")
print(f"longest single outage: {out['minutes'].max()/60:.1f} hours\n")
print("10 longest outages:")
print(out.nlargest(10, "minutes").to_string(index=False))
out.to_csv(OUT, index=False)
print(f"\nsaved -> {OUT}")