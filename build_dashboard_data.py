"""
Bundles all pipeline results into dashboard_data.json.
v2: now also computes each appliance's average 24-hour power profile,
so the dashboard can show *when* each appliance is used (drill-down).
"""
import pandas as pd
import json
from loader import load_meter, APPLIANCES

DATA = r"D:\iot-energy-water-monitor\data"

costs     = pd.read_csv(rf"{DATA}\appliance_costs.csv")
combined  = pd.read_csv(rf"{DATA}\combined_per_minute.csv", index_col="time", parse_dates=["time"])
anomalies = pd.read_csv(rf"{DATA}\anomalies.csv", parse_dates=["time"])
outages   = pd.read_csv(rf"{DATA}\outages.csv", parse_dates=["start", "end"])

combined["hour"] = combined.index.hour
profile  = combined.groupby("hour")[["power_W", "water_pulses"]].mean()
top_anom = anomalies.nlargest(10, "z")
long_out = outages.nlargest(10, "minutes")

# --- NEW: per-appliance 24h average power profile (for drill-down) ---
print("computing per-appliance daily profiles...")
appliance_profiles = {}
for meter_num, name in APPLIANCES.items():
    if name.startswith("mains"):
        continue
    df = load_meter(meter_num)
    p = df["active_power"].clip(lower=0)
    hourly = p.groupby(p.index.hour).mean().reindex(range(24), fill_value=0)
    appliance_profiles[name] = [round(float(v), 1) for v in hourly.values]
    print(f"  {name}: done")

dashboard = {
    "summary": {
        "period_days": 73,
        "monthly_bill_rs": round(costs["monthly_cost_Rs"].sum()),
        "appliances_tracked": int((costs["appliance"] != "other_unmetered").sum()),
        "anomalies_found": int(len(anomalies)),
        "outages_found": int(len(outages)),
        "total_offline_hours": round(outages["minutes"].sum() / 60, 1),
        "longest_outage_hours": round(outages["minutes"].max() / 60, 1),
    },
    # slabs the JS simulator uses to recompute the bill live: [units_in_slab, rate]
    "tariff_slabs": [[200, 3.0], [200, 4.5], [400, 6.5], [400, 7.0], [1000000, 8.0]],
    "appliance_costs": [
        {"appliance": a, "monthly_kwh": round(k, 1), "monthly_cost_rs": round(c)}
        for a, k, c in zip(costs["appliance"], costs["monthly_kWh"], costs["monthly_cost_Rs"])
    ],
    "appliance_profiles": appliance_profiles,
    "daily_profile": [
        {"hour": int(h), "power_w": round(p, 1), "water_pulses": round(w, 1)}
        for h, p, w in zip(profile.index, profile["power_W"], profile["water_pulses"])
    ],
    "top_anomalies": [
        {"time": str(t), "power_w": round(p), "normal_w": round(m), "z": round(z, 1)}
        for t, p, m, z in zip(top_anom["time"], top_anom["power_W"], top_anom["mean"], top_anom["z"])
    ],
    "longest_outages": [
        {"start": str(s), "hours": round(mn / 60, 1)}
        for s, mn in zip(long_out["start"], long_out["minutes"])
    ],
}

OUT = rf"{DATA}\dashboard_data.json"
with open(OUT, "w") as f:
    json.dump(dashboard, f, indent=2)

print("wrote", OUT)
print(json.dumps(dashboard["summary"], indent=2))
