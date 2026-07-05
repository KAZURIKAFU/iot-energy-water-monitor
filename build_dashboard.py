"""
Builds a self-contained INTERACTIVE dashboard.html from dashboard_data.json.
Opens with a double-click (data embedded), deploys to GitHub Pages as-is.

Interactive features:
  - What-if simulator: toggle appliances off, bill recomputes live (real Delhi slabs)
  - Tariff slider: scale tariffs up/down, see the effect
  - Appliance drill-down: click an appliance to see its own 24-hour usage profile
"""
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
data["labels"] = LABELS

s = data["summary"]
payload = json.dumps(data)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dual-Modality Energy &amp; Water Monitor</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  :root {{
    --bg:#eef1f4; --panel:#ffffff; --ink:#161a20; --muted:#697586;
    --line:#e3e7ec; --elec:#e0792b; --elec-soft:#fbeadb;
    --water:#1f8aa6; --water-soft:#dceef3; --alert:#c4413f; --good:#2f9e6f;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font-family:'Inter',system-ui,sans-serif; -webkit-font-smoothing:antialiased; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:32px 20px 64px; }}

  header {{ display:flex; flex-wrap:wrap; align-items:flex-end; justify-content:space-between;
    gap:16px; border-bottom:2px solid var(--ink); padding-bottom:18px; }}
  .title {{ font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:30px; line-height:1.1; letter-spacing:-0.01em; }}
  .title .e {{ color:var(--elec); }} .title .w {{ color:var(--water); }}
  .sub {{ color:var(--muted); font-size:13.5px; margin-top:6px; max-width:560px; }}
  .src {{ font-family:'IBM Plex Mono',monospace; font-size:11px; color:var(--muted); text-align:right; line-height:1.6; }}

  .kpis {{ display:grid; grid-template-columns:repeat(6,1fr); gap:12px; margin:26px 0 30px; }}
  .kpi {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 14px; }}
  .kpi .v {{ font-family:'IBM Plex Mono',monospace; font-weight:600; font-size:23px; letter-spacing:-0.02em; }}
  .kpi .l {{ font-size:11px; color:var(--muted); margin-top:5px; text-transform:uppercase; letter-spacing:.04em; }}

  .eyebrow {{ font-family:'IBM Plex Mono',monospace; font-size:11px; letter-spacing:.12em; text-transform:uppercase;
    color:var(--muted); margin:34px 0 12px; display:flex; align-items:center; gap:10px; }}
  .eyebrow::before {{ content:""; width:18px; height:2px; background:var(--ink); display:inline-block; }}

  .panel {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:18px; }}
  .panel h3 {{ margin:0 0 4px; font-family:'Space Grotesk',sans-serif; font-size:16px; font-weight:600; }}
  .panel p.note {{ margin:0 0 14px; font-size:12.5px; color:var(--muted); }}
  .grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }}

  /* ---- simulator ---- */
  .sim {{ display:grid; grid-template-columns:1.1fr 1fr; gap:20px; }}
  .applist {{ display:flex; flex-direction:column; gap:7px; }}
  .approw {{ display:flex; align-items:center; justify-content:space-between; gap:10px;
    padding:9px 12px; border:1px solid var(--line); border-radius:9px; transition:.12s; }}
  .approw.off {{ opacity:.42; background:#f6f7f9; }}
  .approw .nm {{ font-size:13.5px; cursor:pointer; display:flex; align-items:center; gap:9px; }}
  .approw .nm:hover {{ color:var(--elec); }}
  .approw .rs {{ font-family:'IBM Plex Mono',monospace; font-size:13px; color:var(--muted); margin-left:auto; margin-right:12px; }}
  .dot {{ width:9px; height:9px; border-radius:2px; flex:none; }}
  /* toggle */
  .sw {{ position:relative; width:38px; height:22px; flex:none; }}
  .sw input {{ opacity:0; width:0; height:0; }}
  .slider {{ position:absolute; inset:0; background:#cfd6de; border-radius:22px; cursor:pointer; transition:.15s; }}
  .slider::before {{ content:""; position:absolute; height:16px; width:16px; left:3px; top:3px;
    background:#fff; border-radius:50%; transition:.15s; }}
  .sw input:checked + .slider {{ background:var(--good); }}
  .sw input:checked + .slider::before {{ transform:translateX(16px); }}

  .readout {{ display:flex; flex-direction:column; gap:14px; }}
  .billbox {{ background:var(--ink); color:#fff; border-radius:12px; padding:20px; }}
  .billbox .cur {{ font-family:'IBM Plex Mono',monospace; font-size:38px; font-weight:600; letter-spacing:-0.02em; }}
  .billbox .lab {{ font-size:11px; color:#aeb6c2; text-transform:uppercase; letter-spacing:.05em; margin-top:2px; }}
  .save {{ font-size:13px; margin-top:12px; padding-top:12px; border-top:1px solid #333a45; color:#aeb6c2; }}
  .save b {{ color:var(--good); font-family:'IBM Plex Mono',monospace; }}
  .tariff label {{ font-size:12px; color:var(--muted); display:flex; justify-content:space-between; margin-bottom:7px; }}
  .tariff label b {{ color:var(--elec); font-family:'IBM Plex Mono',monospace; }}
  input[type=range] {{ width:100%; accent-color:var(--elec); }}
  .simchart {{ position:relative; height:150px; margin-top:6px; }}
  .minibtn {{ background:none; border:1px solid var(--line); border-radius:7px; padding:5px 10px;
    font-size:11px; color:var(--muted); cursor:pointer; font-family:'Inter'; }}
  .minibtn:hover {{ border-color:var(--ink); color:var(--ink); }}

  .drill {{ margin-top:16px; border-top:1px dashed var(--line); padding-top:16px; }}
  .drill .dhead {{ font-size:13px; margin-bottom:8px; }}
  .drill .dhead b {{ font-family:'Space Grotesk'; }}
  .drillchart {{ position:relative; height:170px; }}
  .hint {{ font-size:12px; color:var(--muted); font-style:italic; }}

  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th {{ text-align:left; font-weight:500; color:var(--muted); font-size:11px; text-transform:uppercase;
    letter-spacing:.04em; padding:7px 8px; border-bottom:1px solid var(--line); }}
  td {{ padding:8px; border-bottom:1px solid var(--line); font-family:'IBM Plex Mono',monospace; }}
  tr:last-child td {{ border-bottom:none; }}
  .num {{ text-align:right; }} .alertval {{ color:var(--alert); font-weight:600; }}

  .chartbox {{ position:relative; height:300px; }}
  .legend {{ display:flex; gap:18px; font-size:12px; color:var(--muted); margin-top:10px; }}
  .legend i {{ width:11px; height:11px; border-radius:3px; display:inline-block; margin-right:6px; vertical-align:middle; }}
  .legend b {{ color:var(--ink); }}

  footer {{ margin-top:40px; border-top:1px solid var(--line); padding-top:18px; font-size:12px; color:var(--muted); line-height:1.7; }}
  footer b {{ color:var(--ink); }}

  @media (max-width:860px) {{
    .kpis {{ grid-template-columns:repeat(2,1fr); }} .grid2,.sim {{ grid-template-columns:1fr; }} .title {{ font-size:24px; }}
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
    <div class="kpi"><div class="v" id="kpiBill">&#8377;{s['monthly_bill_rs']:,}</div><div class="l">Est. monthly bill</div></div>
    <div class="kpi"><div class="v">{s['appliances_tracked']}</div><div class="l">Appliances tracked</div></div>
    <div class="kpi"><div class="v">{s['anomalies_found']:,}</div><div class="l">Anomalies flagged</div></div>
    <div class="kpi"><div class="v">{s['outages_found']}</div><div class="l">Power outages</div></div>
    <div class="kpi"><div class="v">{s['total_offline_hours']}h</div><div class="l">Total offline</div></div>
    <div class="kpi"><div class="v">{s['longest_outage_hours']}h</div><div class="l">Longest outage</div></div>
  </div>

  <div class="eyebrow">Interactive bill simulator — switch things off, watch it change</div>
  <div class="panel">
    <div class="sim">
      <div>
        <p class="note" style="margin-top:0">Toggle an appliance off to simulate not using it. Bill recomputes on Delhi's
          real telescopic slabs. <b>Click an appliance name</b> to see when it's used during the day.</p>
        <div class="applist" id="applist"></div>
        <button class="minibtn" id="resetBtn" style="margin-top:12px">Reset all</button>
      </div>
      <div class="readout">
        <div class="billbox">
          <div class="cur" id="simBill">&#8377;0</div>
          <div class="lab">Simulated monthly bill</div>
          <div class="save" id="simSave">All appliances on.</div>
        </div>
        <div class="tariff">
          <label>Tariff level <b id="tariffLbl">current (×1.0)</b></label>
          <input type="range" id="tariffSlider" min="50" max="200" value="100" step="5">
        </div>
        <div class="simchart"><canvas id="billChart"></canvas></div>
      </div>
    </div>
    <div class="drill" id="drill" style="display:none">
      <div class="dhead">Daily usage — <b id="drillName"></b> <span class="hint" id="drillHint"></span></div>
      <div class="drillchart"><canvas id="drillChart"></canvas></div>
    </div>
  </div>

  <div class="eyebrow">Daily rhythm — do power and water move together?</div>
  <div class="panel">
    <h3>Average usage by hour of day</h3>
    <p class="note">Electricity peaks mid-afternoon (heat-driven AC); water peaks in the evening (household routine).
      Different clocks — measured correlation ≈ 0.</p>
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
      <p class="note">Flagged when power runs far above normal <i>for that hour of day</i>.</p>
      <table id="anomTable"><thead><tr><th>When</th><th class="num">Power</th><th class="num">Normal</th><th class="num">σ</th></tr></thead><tbody></tbody></table>
    </div>
    <div class="panel">
      <h3>Longest power outages</h3>
      <p class="note">Real grid blackouts — the conditions the patent's offline module is built for.</p>
      <table id="outTable"><thead><tr><th>Started</th><th class="num">Duration</th></tr></thead><tbody></tbody></table>
    </div>
  </div>

  <footer>
    <b>Data &amp; method.</b> Real measurements from the iAWE dataset (IIT Gandhinagar) — one New Delhi household, 73 days,
    electricity at appliance level, water from a pulse meter (~32M events cleaned to per-minute flow). Nothing is simulated.<br>
    <b>Honest limits.</b> The simulator recomputes the energy charge on real DERC slabs; it excludes subsidy, fixed charges and
    surcharges, and applies current tariffs to 2013 usage. ~52% of energy is unmetered. Water is pulse rate, not litres.
    Anomaly detection is a statistical hour-of-day baseline (v1).
  </footer>

</div>

<script>
const DATA = {payload};
const ELEC='#e0792b', WATER='#1f8aa6', ALERT='#c4413f', MUTED='#697586', GOOD='#2f9e6f';
Chart.defaults.font.family = "'IBM Plex Mono', monospace";
Chart.defaults.font.size = 11;
Chart.defaults.color = MUTED;

const palette = ['#e0792b','#ef9a4d','#1f8aa6','#4aa9bf','#7bbecd','#9c8b7a','#b8a999','#cabdb0','#dcd3c8','#c4413f'];
const SLABS = DATA.tariff_slabs;
const costs = DATA.appliance_costs;
const OTHER = costs.find(c => c.appliance === 'other_unmetered');
const APPS  = costs.filter(c => c.appliance !== 'other_unmetered');

// colour per appliance (by index in full costs list)
const colourOf = {{}};
costs.forEach((c,i) => colourOf[c.appliance] = palette[i] || MUTED);

// ---- state ----
const active = {{}};
APPS.forEach(c => active[c.appliance] = true);
let tariffMult = 1.0;
let drilled = null;

// telescopic bill for a monthly kWh figure, at a tariff multiplier
function bill(units) {{
  let cost = 0, rem = units;
  for (const [size, rate] of SLABS) {{
    const take = Math.min(rem, size);
    cost += take * rate * tariffMult;
    rem -= take;
    if (rem <= 0) break;
  }}
  return cost;
}}
function totalKwh(useToggles) {{
  let t = OTHER ? OTHER.monthly_kwh : 0;
  APPS.forEach(c => {{ if (!useToggles || active[c.appliance]) t += c.monthly_kwh; }});
  return t;
}}

// ---- doughnut ----
const billChart = new Chart(document.getElementById('billChart'), {{
  type:'doughnut',
  data:{{ labels:[], datasets:[{{ data:[], backgroundColor:[], borderColor:'#fff', borderWidth:2 }}] }},
  options:{{ cutout:'62%', plugins:{{ legend:{{ display:false }},
    tooltip:{{ callbacks:{{ label:c=>` ${{c.label}}: \u20b9${{Math.round(c.raw)}}` }} }} }} }}
}});

function recompute() {{
  const cur  = bill(totalKwh(true));
  const base = bill(totalKwh(false));   // everything on, same tariff
  const save = base - cur;

  document.getElementById('simBill').innerHTML = '\u20b9' + Math.round(cur).toLocaleString();
  document.getElementById('kpiBill').innerHTML = '\u20b9' + Math.round(cur).toLocaleString();
  const off = APPS.filter(c => !active[c.appliance]);
  document.getElementById('simSave').innerHTML = off.length === 0
    ? 'All appliances on.'
    : `Saving <b>\u20b9${{Math.round(save)}}/mo</b> (\u20b9${{Math.round(save*12)}}/yr) with ${{off.length}} off.`;

  // doughnut: active appliances + always-on unmetered, current tariff shares
  const shown = APPS.filter(c => active[c.appliance]).concat(OTHER ? [OTHER] : []);
  billChart.data.labels = shown.map(c => c.label);
  billChart.data.datasets[0].data = shown.map(c => c.monthly_cost_rs);
  billChart.data.datasets[0].backgroundColor = shown.map(c => colourOf[c.appliance]);
  billChart.update();

  // reflect off-state visually
  APPS.forEach(c => {{
    const row = document.getElementById('row_' + c.appliance);
    if (row) row.classList.toggle('off', !active[c.appliance]);
  }});
}}

// ---- build appliance rows ----
const list = document.getElementById('applist');
APPS.forEach(c => {{
  const row = document.createElement('div');
  row.className = 'approw'; row.id = 'row_' + c.appliance;
  row.innerHTML =
    `<span class="nm" data-app="${{c.appliance}}"><span class="dot" style="background:${{colourOf[c.appliance]}}"></span>${{c.label}}</span>`
    + `<span class="rs">\u20b9${{c.monthly_cost_rs}}/mo</span>`
    + `<label class="sw"><input type="checkbox" checked data-toggle="${{c.appliance}}"><span class="slider"></span></label>`;
  list.appendChild(row);
}});

// toggle handlers
list.querySelectorAll('input[data-toggle]').forEach(cb => {{
  cb.addEventListener('change', e => {{ active[e.target.dataset.toggle] = e.target.checked; recompute(); }});
}});
// drill-down handlers (click name)
list.querySelectorAll('.nm').forEach(nm => {{
  nm.addEventListener('click', () => showDrill(nm.dataset.app));
}});

document.getElementById('resetBtn').addEventListener('click', () => {{
  APPS.forEach(c => active[c.appliance] = true);
  list.querySelectorAll('input[data-toggle]').forEach(cb => cb.checked = true);
  recompute();
}});

document.getElementById('tariffSlider').addEventListener('input', e => {{
  tariffMult = e.target.value / 100;
  document.getElementById('tariffLbl').textContent =
    (tariffMult === 1 ? 'current ' : '') + '(×' + tariffMult.toFixed(2) + ')';
  recompute();
}});

// ---- drill-down chart ----
let drillChart = null;
function showDrill(app) {{
  const prof = DATA.appliance_profiles[app];
  if (!prof) return;
  drilled = app;
  document.getElementById('drill').style.display = 'block';
  document.getElementById('drillName').textContent = DATA.labels[app] || app;
  const peak = prof.indexOf(Math.max(...prof));
  document.getElementById('drillHint').textContent = `— busiest around ${{peak}}:00`;
  const labels = prof.map((_, h) => h + ':00');
  if (!drillChart) {{
    drillChart = new Chart(document.getElementById('drillChart'), {{
      type:'bar',
      data:{{ labels, datasets:[{{ data:prof, backgroundColor:colourOf[app] }}] }},
      options:{{ plugins:{{legend:{{display:false}}}},
        scales:{{ y:{{ title:{{display:true,text:'avg watts'}}, grid:{{color:'#eef1f4'}} }},
                 x:{{ grid:{{display:false}}, ticks:{{maxTicksLimit:13}} }} }} }}
    }});
  }} else {{
    drillChart.data.labels = labels;
    drillChart.data.datasets[0].data = prof;
    drillChart.data.datasets[0].backgroundColor = colourOf[app];
    drillChart.update();
  }}
}}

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
    scales:{{ y:{{ position:'left', title:{{display:true,text:'watts',color:ELEC}}, grid:{{color:'#eef1f4'}} }},
      y1:{{ position:'right', title:{{display:true,text:'pulses/min',color:WATER}}, grid:{{drawOnChartArea:false}} }},
      x:{{ grid:{{display:false}}, ticks:{{maxTicksLimit:13}} }} }} }}
}});

// ---- tables ----
const at = document.querySelector('#anomTable tbody');
DATA.top_anomalies.forEach(d => {{
  at.insertAdjacentHTML('beforeend',
    `<tr><td>${{d.time.slice(5,16).replace(' ','  ')}}</td><td class="num alertval">${{d.power_w.toLocaleString()}}W</td>
     <td class="num">${{d.normal_w}}W</td><td class="num">${{d.z}}</td></tr>`);
}});
const ot = document.querySelector('#outTable tbody');
DATA.longest_outages.forEach(d => {{
  ot.insertAdjacentHTML('beforeend', `<tr><td>${{d.start.slice(0,16)}}</td><td class="num">${{d.hours}} h</td></tr>`);
}});

recompute();  // initial render
</script>
</body>
</html>
"""

OUT.write_text(html, encoding="utf-8")
print("wrote interactive dashboard ->", OUT)
