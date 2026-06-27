from loader import load_meter

for n in range(1, 13):
    df = load_meter(n)
    cols = list(df.columns)
    if "active_power" in df.columns:
        p = df["active_power"]
        print(f"meter{n:<3} rows={len(df):>8}  mean={p.mean():>7.1f}W  max={p.max():>7.1f}W  kWh={p.sum()/3.6e6:>6.1f}  cols={cols}")
    else:
        print(f"meter{n:<3} rows={len(df):>8}  NO active_power  cols={cols}")