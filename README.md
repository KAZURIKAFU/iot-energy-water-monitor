# Dual-Modality Electricity & Water Monitor

Appliance-level electricity **and** water monitoring on real household data — a working
proof-of-concept for Indian patent application **No. 202511133374 A**
(*Dual-Modality IoT System for Real-Time Electricity and Water Monitoring with AI-Driven
Conservation and Behavioral Feedback*, **Filed & Published**).

**Live dashboard:** https://kazurikafu.github.io/iot-energy-water-monitor/dashboard.html

![Dashboard — bill simulator](assets/dashboard.png)
![Dashboard — daily rhythm, anomalies & outages](assets/dashboard2.png)

---

## What this is

Most energy monitors stop at a single whole-house number. This project demonstrates the
patent's core idea — tracking **two** utilities (electricity and water) down to the
appliance / fixture level — against a real dataset rather than simulated values.

It is built on **iAWE** (Indian dataset for Ambient Water and Energy), recorded in a single
New Delhi home over 73 days at one-second resolution: electricity at appliance level plus
two water-flow meters. Everything in the dashboard is computed from those real measurements.
**Nothing is simulated.**

## Key findings (this household)

- **Air conditioning dominates** — the two AC units are ~37% of all measured energy, about
  **₹600/month** on current Delhi (DERC) tariffs.
- **The biggest cost is what isn't metered** — ~52% of consumption (lights, fans, other
  outlets) is unmetered, the single largest line on the bill at ~₹845/month. The honest
  takeaway: the highest-value next sensor is on the loads nobody is watching.
- **Electricity and water are decoupled here** — measured correlation ≈ 0. Electricity peaks
  in the afternoon (heat-driven AC); water peaks in the evening (household routine). They run
  on different clocks. A naive "they move together" claim would not survive this data — so the
  project reports the real, null result.
- **Real grid outages** — 103 power cuts detected, 108.8 hours offline total, longest **8.6 h**.
  This independently matches iAWE's documented ~9-hour outages, and shows the offline conditions
  the patent's offline module is designed for are real.

## Interactive dashboard

A static, self-contained `dashboard.html` (data embedded — opens with a double-click, deploys
to GitHub Pages as-is):

- **Bill simulator** — toggle any appliance off and the monthly bill recomputes live on Delhi's
  real telescopic slabs, showing rupees saved per month and per year.
- **Tariff slider** — scale tariffs up or down to see the effect on the bill.
- **Appliance drill-down** — click an appliance to see its own 24-hour usage profile.
- Plus the by-hour electricity/water rhythm, top anomalies, and longest outages.

---

## How it works

The Python pipeline turns raw iAWE files into the small JSON the dashboard reads:

| Script | Role |
|---|---|
| `loader.py` | Reads the iAWE HDF5 directly (h5py), decodes each meter's own column schema, maps meters → appliances. |
| `water_cache.py` | Cleans ~32M raw water pulse rows → per-minute flow (cached). |
| `cost_layer.py` | Whole-house bill on Delhi's telescopic slabs, split per appliance. |
| `correlate.py` / `daily_profile.py` | Aligns electricity & water per minute; tests their relationship. |
| `anomaly_detect.py` | Flags power far above normal **for its hour of day** (z-score baseline). |
| `outage_detect.py` | Detects contiguous no-power windows (real grid blackouts). |
| `build_dashboard_data.py` | Bundles all results + per-appliance profiles into `dashboard_data.json`. |
| `build_dashboard.py` | Renders that JSON into the self-contained `dashboard.html`. |

## Setup & run

```bash
# 1. environment
conda create -n iawe python=3.12 -c conda-forge -y
conda activate iawe
pip install -r requirements.txt

# 2. get the data (not in this repo — ~1.5 GB)
#    Download iAWE from: https://iawe.github.io  ->  place iawe.h5 and
#    water_meter.csv.tar.gz in ./data, then:  tar -xzf data/water_meter.csv.tar.gz -C data

# 3. run the pipeline
python water_cache.py
python cost_layer.py
python correlate.py
python anomaly_detect.py
python outage_detect.py
python build_dashboard_data.py   # bundles results -> dashboard_data.json
python build_dashboard.py        # -> dashboard.html
```

## Honest limitations

- **Appliance breakdown uses iAWE's ground-truth submeters**, not a NILM disaggregation
  algorithm. Separating appliances from the aggregate signal is the natural next step.
- **Water is pulse rate, not litres** — the meter's litres-per-pulse calibration is pending.
- **The bill is energy-charge only** — excludes Delhi's subsidy, fixed charges, and PPAC
  surcharge, and applies current tariffs to 2013 consumption (a "what would this cost now" view).
- **Anomaly detection is a v1** statistical baseline (hour-of-day z-score); a robust (MAD) or
  learned model is the upgrade path. It catches high-side spikes, not silent failures.
- The dashboard **visualises recorded data**; live streaming is the hardware extension of the patent.

## Tech

Python · pandas · h5py · NumPy · Chart.js · GitHub Pages

## Data credit

iAWE dataset — Batra et al., IIIT Delhi / IIT Gandhinagar. https://iawe.github.io

## Author

Abhay Sharma — IoT & Big Data ML Engineer
GitHub [@KAZURIKAFU](https://github.com/KAZURIKAFU) · [LinkedIn](https://www.linkedin.com/in/abhay-sharma-426702208)
