# ⚡ WattWise AI

Smart energy monitoring for campuses.

## The problem
Equipment left on or running faulty can waste electricity for weeks before
anyone notices on the monthly bill.

## Our solution
WattWise AI compares each building's hourly use with its normal pattern,
flags unusual hours, estimates the extra cost and helps track the fix.

## What we built
- **Dashboard:** total use, alert hours, extra units, extra cost, a graph of
  actual against normal use, and a waste map
- **Alerts:** unusual hours, what to check, and a downloadable list
- **Inspection:** a log of what was found and fixed
- **Savings:** extra use per day before and after a fix
- **Settings:** CSV upload, learning period, alert limit and tariff

## How it works
1. Load hourly meter readings.
2. Learn normal use from the readings before a chosen date.
3. Flag hours that are well above normal.
4. Inspect the building and record the fix.
5. Compare use before and after.

## Tech stack
Python, Streamlit, pandas, NumPy, Plotly and SQLite

## Run it
    pip install -r requirements.txt
    python -m streamlit run app.py

## CSV format
    building_id,timestamp,energy_kwh
    Lab Block,2026-01-01 00:00:00,30.5

## Demo data
The built-in data is simulated, with a night-time fault in Lab Block in March.

## Limitations
- Results on simulated data do not prove real-world accuracy.
- Suggestions are not a confirmed diagnosis.
- Savings do not yet account for weather.
## Who it helps
- **Facility managers:** find unusual use early
- **Maintenance staff:** know what to check first
- **College management:** see the estimated cost of waste

## Project structure
| File | Purpose |
|---|---|
| `app.py` | Main dashboard |
| `anomaly_detection.py` | Finds unusual hours |
| `explanations.py` | Suggests what to check |
| `ui.py` | Page design and visuals |
| `prepare_bdg2.py` | Prepares BDG2 data |
| `train_model.py` | Trains the model |
| `requirements.txt` | Required packages |

## How to use
1. Open the app and pick a building.
2. View its energy use on the Dashboard.
3. Check unusual hours on the Alerts page.
4. Record your findings on the Inspection page.
5. Enter the fix date on the Savings page.

## Try the demo
Choose **Lab Block** to see the simulated night-time fault, then compare
use before and after 20 March 2026.

## Future scope
- Live readings from smart meters
- Email or SMS alerts
- Weather-adjusted savings
- Permanent cloud storage for inspection records
- Separate logins for staff and management

## Team
- N.Hamsini: project setup
- Sai Ramya: data, detection and training
- Safiya Nasreen: alert explanations
- Ch.Lohitha: campus dashboard