from loader import load_meter, APPLIANCES

mains_kwh = 0.0
appliances = []

for meter_num, name in APPLIANCES.items():
    df = load_meter(meter_num)
    kwh = df["active_power"].clip(lower=0).sum() / 3.6e6
    if name.startswith("mains"):
        mains_kwh += kwh
    else:
        appliances.append((name, kwh))

appliances.sort(key=lambda x: x[1], reverse=True)

print(f"WHOLE-HOUSE total (mains): {mains_kwh:.1f} kWh\n")
print(f"{'appliance':<20}{'kWh':>8}{'% of mains':>12}")
print("-" * 40)
for name, kwh in appliances:
    pct = 100 * kwh / mains_kwh if mains_kwh else 0
    print(f"{name:<20}{kwh:>8.1f}{pct:>11.1f}%")