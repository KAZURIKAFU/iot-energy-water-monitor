import pandas as pd
import json

DATA = r"D:\iot-energy-water-monitor\data"

costs     = pd.read_csv(rf"{DATA}\appliance_costs.csv")
combined  = pd.read_csv(rf"{DATA}\combined_per_minute.csv", index_col="time", parse_dates=["time"])
anomalies = pd.read_csv(rf"{DATA}\anomalies.csv", parse_dates=["time"])
outages   = pd.read_csv(rf"{DATA}\outages.csv", parse_dates=["start", "end"])

combined["hour"] = combined.index.hour
profile  = combined.groupby("hour")[["power_W", "water_pulses"]].mean()
top_anom = anomalies.nlargest(10, "z")
long_out = outages.nlargest(10, "minutes")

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
    "appliance_costs": [
        {"appliance": a, "monthly_kwh": round(k, 1), "monthly_cost_rs": round(c)}
        for a, k, c in zip(costs["appliance"], costs["monthly_kWh"], costs["monthly_cost_Rs"])
    ],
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

print("wrote", OUT, "\n")
print(json.dumps(dashboard["summary"], indent=2))