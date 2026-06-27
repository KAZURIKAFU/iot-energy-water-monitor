import pandas as pd
from loader import load_meter, APPLIANCES

OUT = r"D:\iot-energy-water-monitor\data\appliance_costs.csv"
SLABS = [(200, 3.00), (200, 4.50), (400, 6.50), (400, 7.00), (float("inf"), 8.00)]

def monthly_bill(units):
    cost, remaining = 0.0, units
    for size, rate in SLABS:
        take = min(remaining, size)
        cost += take * rate
        remaining -= take
        if remaining <= 0:
            break
    return cost

appliance_kwh, mains_kwh, period_days = {}, 0.0, None
for meter_num, name in APPLIANCES.items():
    df = load_meter(meter_num)
    kwh = df["active_power"].clip(lower=0).sum() / 3.6e6
    if period_days is None:
        period_days = (df.index.max() - df.index.min()).days
    if name.startswith("mains"):
        mains_kwh += kwh
    else:
        appliance_kwh[name] = kwh

months = period_days / 30.4
monthly_mains = mains_kwh / months
bill = monthly_bill(monthly_mains)

print(f"period: {period_days} days (~{months:.1f} months)")
print(f"whole-house: {mains_kwh:.0f} kWh total -> {monthly_mains:.0f} kWh/month")
print(f"estimated MONTHLY energy bill (DERC slabs): Rs {bill:,.0f}\n")

metered = sum(appliance_kwh.values())
rows = []
for name, kwh in sorted(appliance_kwh.items(), key=lambda x: -x[1]):
    rows.append((name, kwh / months, (kwh / mains_kwh) * bill))
rows.append(("other_unmetered", (mains_kwh - metered) / months,
             (1 - metered / mains_kwh) * bill))

result = pd.DataFrame(rows, columns=["appliance", "monthly_kWh", "monthly_cost_Rs"])
result.to_csv(OUT, index=False)
print(result.to_string(index=False))
print(f"\nsaved -> {OUT}")