import json
from pathlib import Path

DATA = Path(r"D:\iot-energy-water-monitor\data")
OUT  = Path(r"D:\iot-energy-water-monitor\dashboard.html")

data = json.loads((DATA / "dashboard_data.json").read_text())

LABELS = {
    "air_conditioner_1": "Air Conditioner 1", "air_conditioner_2": "Air Conditioner 2",
    "fridge": "Fridge", "laptop": "Laptop", "television": "Television",
    "washing_machine": "Washing Machine", "clothes_iron": "Clothes Iron",
    "water_filter": "Water Filter", "kitchen_outlets": "Kitchen Outlets",
    "other_unmetered": "Other / Unmetered",
}
for row in data["appliance_costs"]:
    row["label"] = LABELS.get(row["appliance"], row["appliance"])

s = data["summary"]
payload = json.dumps(data)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dual-Modality Energy &amp; Water Monitor</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  :root {{
    --bg:#eef1f4; --panel:#ffffff; --ink:#161a20; --muted:#697586;
    --line:#e3e7ec; --elec:#e0792b; --elec-soft:#fbeadb;
    --water:#1f8aa6; --water-soft:#dceef3; --alert:#c4413f;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font-family:'Inter',system-ui,sans-serif; -webkit-font-smoothing:antialiased; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:32px 20px 64px; }}

  header {{ display:flex; flex-wrap:wrap; align-items:flex-end; justify-content:space-between;
    gap:16px; border-bottom:2px solid var(--ink); padding-bottom:18px; margin-bottom:6px; }}
  .title {{ font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:30px;
    line-height:1.1; letter-spacing:-0.01em; }}
  .title .e {{ color:var(--elec); }} .title .w {{ color:var(--water); }}
  .sub {{ color:var(--muted); font-size:13.5px; margin-top:6px; max-width:560px; }}
  .src {{ font-family:'IBM Plex Mono',monospace; font-size:11px; color:var(--muted);
    text-align:right; line-height:1.6; }}

  .kpis {{ display:grid; grid-template-columns:repeat(6,1fr); gap:12px; margin:26px 0 30px; }}
  .kpi {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 14px; }}
  .kpi .v {{ font-family:'IBM Plex Mono',monospace; font-weight:600; font-size:23px; letter-spacing:-0.02em; }}
  .kpi .l {{ font-size:11px; color:var(--muted); margin-top:5px; text-transform:uppercase; letter-spacing:.04em; }}
  .kpi.bill {{ background:var(--ink); }} .kpi.bill .v {{ color:#fff; }} .kpi.bill .l {{ color:#aeb6c2; }}

  .eyebrow {{ font-family:'IBM Plex Mono',monospace; font-size:11px; letter-spacing:.12em;
    text-transform:uppercase; color:var(--muted); margin:34px 0 12px; display:flex; align-items:center; gap:10px; }}
  .eyebrow::before {{ content:""; width:18px; height:2px; background:var(--ink); display:inline-block; }}

  .grid2 {{ display:grid; grid-template-columns:1.05fr 1fr; gap:16px; }}
  .panel {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:18px; }}
  .panel h3 {{ margin:0 0 4px; font-family:'Space Grotesk',sans-serif; font-size:16px; font-weight:600; }}
  .panel p.note {{ margin:0 0 14px; font-size:12.5px; color:var(--muted); }}

  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th {{ text-align:left; font-weight:500; color:var(--muted); font-size:11px; text-transform:uppercase;
    letter-spacing:.04em; padding:7px 8px; border-bottom:1px solid var(--line); }}
  td {{ padding:8px; border-bottom:1px solid var(--line); font-family:'IBM Plex Mono',monospace; }}
  td.name {{ font-family:'Inter',sans-serif; }}
  tr:last-child td {{ border-bottom:none; }}
  .num {{ text-align:right; }}
  .chip {{ display:inline-block; width:9px; height:9px; border-radius:2px; margin-right:8px; vertical-align:middle; }}
  .alertval {{ color:var(--alert); font-weight:600; }}

  .chartbox {{ position:relative; height:300px; }}
  .legend {{ display:flex; gap:18px; font-size:12px; color:var(--muted); margin-top:10px; }}
  .legend span b {{ color:var(--ink); }}
  .legend i {{ width:11px; height:11px; border-radius:3px; display:inline-block; margin-right:6px; vertical-align:middle; }}

  .insight {{ background:var(--elec-soft); border:1px solid #f0d6bd; border-radius:10px;
    padding:13px 15px; font-size:13px; margin-top:14px; }}
  .insight b {{ color:var(--elec); }}

  footer {{ margin-top:40px; border-top:1px solid var(--line); padding-top:18px;
    font-size:12px; color:var(--muted); line-height:1.7; }}
  footer b {{ color:var(--ink); }}

  @media (max-width:860px) {{
    .kpis {{ grid-template-columns:repeat(2,1fr); }} .grid2 {{ grid-template-columns:1fr; }}
    .title {{ font-size:24px; }}
  }}
</style>
</head>
<body>
<div class="wrap">

  <header>
    <div>
      <div class="title"><span class="e">Electricity</span> &amp; <span class="w">Water</span> Monitor</div>
      <div class="sub">Dual-modality appliance-level monitoring — proof-of-concept for Indian patent
        App. 202511133374&nbsp;A. Built on the real iAWE dataset: one New Delhi home, 73 days, second-by-second.</div>
    </div>
    <div class="src">iAWE / IIT&nbsp;Gandhinagar<br>2013-05-24 — 2013-08-05<br>tariff: DERC FY2025-26</div>
  </header>

  <div class="kpis">
    <div class="kpi bill"><div class="v">&#8377;{s['monthly_bill_rs']:,}</div><div class="l">Est. monthly bill</div></div>
    <div class="kpi"><div class="v">{s['appliances_tracked']}</div><div class="l">Appliances tracked</div></div>
    <div class="kpi"><div class="v">{s['anomalies_found']:,}</div><div class="l">Anomalies flagged</div></div>
    <div class="kpi"><div class="v">{s['outages_found']}</div><div class="l">Power outages</div></div>
    <div class="kpi"><div class="v">{s['total_offline_hours']}h</div><div class="l">Total offline</div></div>
    <div class="kpi"><div class="v">{s['longest_outage_hours']}h</div><div class="l">Longest outage</div></div>
  </div>

  <div class="eyebrow">Where the bill goes</div>
  <div class="grid2">
    <div class="panel">
      <h3>Monthly bill, split by appliance</h3>
      <p class="note">Whole-house bill computed on Delhi's telescopic slabs, then divided by each appliance's measured share.</p>
      <div class="chartbox"><canvas id="billChart"></canvas></div>
    </div>
    <div class="panel">
      <h3>Cost breakdown</h3>
      <p class="note">Energy charges only — excludes subsidy, fixed charges &amp; surcharges.</p>
      <table id="billTable"><thead><tr><th>Appliance</th><th class="num">kWh/mo</th><th class="num">&#8377;/mo</th></tr></thead><tbody></tbody></table>
      <div class="insight"><b>Air conditioning is &#8377;600/month</b> — but the biggest single line is everything <i>unmetered</i> (lights, fans, other outlets), a real ~52% of the bill the system can't yet see.</div>
    </div>
  </div>

  <div class="eyebrow">Daily rhythm — do power and water move together?</div>
  <div class="panel">
    <h3>Average usage by hour of day</h3>
    <p class="note">Electricity peaks mid-afternoon (air conditioning, heat-driven); water peaks in the evening (household routine). They run on different clocks — measured correlation ≈ 0.</p>
    <div class="chartbox"><canvas id="profileChart"></canvas></div>
    <div class="legend">
      <span><i style="background:var(--elec)"></i>Electricity — <b>avg watts</b></span>
      <span><i style="background:var(--water)"></i>Water — <b>pulses / min</b></span>
    </div>
  </div>

  <div class="eyebrow">What the system caught</div>
  <div class="grid2">
    <div class="panel">
      <h3>Top consumption anomalies</h3>
      <p class="note">Flagged when power runs far above normal <i>for that hour of day</i> — so the 4&nbsp;PM AC peak isn't flagged, but 3&nbsp;kW at 2&nbsp;AM is.</p>
      <table id="anomTable"><thead><tr><th>When</th><th class="num">Power</th><th class="num">Normal</th><th class="num">σ</th></tr></thead><tbody></tbody></table>
    </div>
    <div class="panel">
      <h3>Longest power outages</h3>
      <p class="note">Real grid blackouts detected in the data — the conditions the patent's offline module is built for.</p>
      <table id="outTable"><thead><tr><th>Started</th><th class="num">Duration</th></tr></thead><tbody></tbody></table>
    </div>
  </div>

  <footer>
    <b>Data &amp; method.</b> Real measurements from the iAWE dataset (IIT Gandhinagar) — a single New Delhi
    household, 73 days, electricity at appliance level via NILMTK HDF5, water from a pulse meter (~32M events cleaned to per-minute flow).
    Nothing here is simulated.<br>
    <b>Honest limits.</b> Water is shown as pulse rate, not litres (meter calibration pending). The bill is energy-charge only and applies
    current Delhi tariffs to 2013 consumption. ~52% of energy is unmetered. Anomaly detection is a statistical hour-of-day baseline (v1).
    This dashboard visualises recorded data; live streaming is the hardware extension of the patent.
  </footer>

</div>

<script>
const DATA = {payload};
const ELEC = '#e0792b', WATER = '#1f8aa6', ALERT = '#c4413f', INK='#161a20', MUTED='#697586';
Chart.defaults.font.family = "'IBM Plex Mono', monospace";
Chart.defaults.font.size = 11;
Chart.defaults.color = MUTED;

// ---- bill doughnut ----
const palette = ['#e0792b','#ef9a4d','#1f8aa6','#4aa9bf','#7bbecd','#9c8b7a','#b8a999','#cabdb0','#dcd3c8','#c4413f'];
const costs = DATA.appliance_costs.filter(d => d.monthly_cost_rs > 0);
new Chart(document.getElementById('billChart'), {{
  type:'doughnut',
  data:{{ labels:costs.map(d=>d.label),
    datasets:[{{ data:costs.map(d=>d.monthly_cost_rs), backgroundColor:palette, borderColor:'#fff', borderWidth:2 }}] }},
  options:{{ cutout:'58%', plugins:{{ legend:{{ position:'right', labels:{{ font:{{family:"'Inter'",size:11}}, boxWidth:11, padding:9 }} }},
    tooltip:{{ callbacks:{{ label:c=>` ${{c.label}}: \u20b9${{c.raw}}` }} }} }} }}
}});

// ---- bill table ----
const bt = document.querySelector('#billTable tbody');
DATA.appliance_costs.forEach((d,i)=>{{
  bt.insertAdjacentHTML('beforeend',
    `<tr><td class="name"><span class="chip" style="background:${{palette[i]||MUTED}}"></span>${{d.label}}</td>
     <td class="num">${{d.monthly_kwh}}</td><td class="num">\u20b9${{d.monthly_cost_rs}}</td></tr>`);
}});

// ---- daily profile (dual axis) ----
const p = DATA.daily_profile;
new Chart(document.getElementById('profileChart'), {{
  type:'line',
  data:{{ labels:p.map(d=>d.hour+':00'),
    datasets:[
      {{ label:'Electricity (W)', data:p.map(d=>d.power_w), borderColor:ELEC, backgroundColor:'rgba(224,121,43,.08)',
         fill:true, tension:.35, yAxisID:'y', pointRadius:0, borderWidth:2.5 }},
      {{ label:'Water (pulses/min)', data:p.map(d=>d.water_pulses), borderColor:WATER, backgroundColor:'transparent',
         tension:.35, yAxisID:'y1', pointRadius:0, borderWidth:2.5, borderDash:[5,4] }} ]}},
  options:{{ interaction:{{mode:'index',intersect:false}}, plugins:{{legend:{{display:false}}}},
    scales:{{
      y:{{ position:'left', title:{{display:true,text:'watts',color:ELEC}}, grid:{{color:'#eef1f4'}} }},
      y1:{{ position:'right', title:{{display:true,text:'pulses/min',color:WATER}}, grid:{{drawOnChartArea:false}} }},
      x:{{ grid:{{display:false}}, ticks:{{ maxTicksLimit:13 }} }} }} }}
}});

// ---- anomalies table ----
const at = document.querySelector('#anomTable tbody');
DATA.top_anomalies.forEach(d=>{{
  const t = d.time.slice(5,16).replace(' ','  ');
  at.insertAdjacentHTML('beforeend',
    `<tr><td>${{t}}</td><td class="num alertval">${{d.power_w.toLocaleString()}}W</td>
     <td class="num">${{d.normal_w}}W</td><td class="num">${{d.z}}</td></tr>`);
}});

// ---- outages table ----
const ot = document.querySelector('#outTable tbody');
DATA.longest_outages.forEach(d=>{{
  ot.insertAdjacentHTML('beforeend',
    `<tr><td>${{d.start.slice(0,16)}}</td><td class="num">${{d.hours}} h</td></tr>`);
}});
</script>
</body>
</html>
"""

OUT.write_text(html, encoding="utf-8")
print("wrote dashboard ->", OUT)
print(f"open it in a browser, or run a local server to preview:\n  cd {OUT.parent}\n  python -m http.server 8000")