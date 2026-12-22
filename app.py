import sqlite3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import ui
from anomaly_detection import detect
from explanations import explain

LIME, RED = "#C5E65A", "#FF7A59"
st.set_page_config(page_title="WattWise AI", page_icon="⚡", layout="wide")
ui.setup()

@st.cache_data
def sample():
    """SIMULATED data: three blocks, with a night fault in Lab Block that stops after 20 March."""
    t = pd.date_range("2026-01-01", "2026-04-15 23:00", freq="h")
    rng = np.random.default_rng(1)
    frames = []
    for name, day, night in [("Classroom Block", 70, 25), ("Lab Block", 90, 30), ("Library", 55, 20)]:
        use = np.where((t.hour >= 8) & (t.hour < 18), day, night) + rng.normal(0, 2, len(t))
        if name == "Lab Block":
            use[(t >= "2026-03-05") & (t < "2026-03-20") & (t.hour < 5)] += 45
        frames.append(pd.DataFrame({"timestamp": t, "building_id": name, "energy_kwh": use.round(1)}))
    return pd.concat(frames)

@st.cache_data
def run(data, train_end, limit):
    return detect(data, train_end, limit)

db = sqlite3.connect("inspections.db")
db.execute("CREATE TABLE IF NOT EXISTS log(building TEXT, date TEXT, finding TEXT, action TEXT)")

with st.sidebar:
    st.caption("Smart energy monitoring for campuses")
    page = st.radio("Menu", ["Dashboard", "Alerts", "Inspection", "Savings"])
    file = st.file_uploader("CSV: timestamp, building_id, energy_kwh", type="csv")
    train_end = st.date_input("Learn normal use before", pd.Timestamp("2026-03-01"))
    limit = st.slider("Alert when above normal by (%)", 10, 100, 30) / 100
    tariff = st.number_input("Tariff (₹ per kWh)", 1.0, 30.0, 8.0)

try:
    res = run(pd.read_csv(file) if file else sample(), str(train_end), limit)
except (ValueError, KeyError) as e:
    st.error(f"Could not read this data: {e}")
    st.stop()

if not file:
    st.info("Showing simulated sample data, not real meter readings.")
building = st.selectbox("Building", sorted(res.building_id.unique()))
data = res[res.building_id == building]
alerts = data[data.is_anomaly]
ui.hero(f"{page}: {building}", "Smart energy monitoring for campuses")

if page == "Dashboard":
    extra = alerts.excess_kwh.sum()
    c = st.columns(4)
    c[0].metric("Total use", f"{data.energy_kwh.sum():,.0f} kWh")
    c[1].metric("Alert hours", len(alerts))
    c[2].metric("Extra units", f"{extra:,.0f} kWh")
    c[3].metric("Extra cost", f"₹{extra * tariff:,.0f}")
    fig = go.Figure()
    fig.add_scatter(x=data.timestamp, y=data.expected_kwh, name="Normal", line=dict(color="#8FA896", width=1))
    fig.add_scatter(x=data.timestamp, y=data.energy_kwh, name="Actual", line=dict(color=LIME, width=1.5))
    fig.add_scatter(x=alerts.timestamp, y=alerts.energy_kwh, name="Alert", mode="markers", marker=dict(color=RED, size=7))
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      yaxis_title="kWh", height=430, legend_orientation="h")
    st.plotly_chart(fig, theme=None)
    ui.waste_map(data)

elif page == "Alerts":
    if alerts.empty:
        st.success("No unusual hours found.")
    else:
        top = alerts.sort_values("excess_kwh", ascending=False)
        row = top.iloc[0]
        what, check = explain(row)
        st.warning(what)
        st.write("**Please check:** " + check)
        st.caption("These are suggestions, not a confirmed diagnosis.")
        table = top[["timestamp", "energy_kwh", "expected_kwh", "excess_kwh", "severity"]]
        table.columns = ["Time", "Used (kWh)", "Normal (kWh)", "Extra (kWh)", "Severity"]
        st.dataframe(table.round(1), hide_index=True)
        st.download_button("Download alerts", table.to_csv(index=False), "alerts.csv")

elif page == "Inspection":
    with st.form("f", clear_on_submit=True):
        date = st.date_input("Inspection date", pd.Timestamp("2026-03-20"))
        finding = st.text_input("What did you find?")
        action = st.text_input("What was fixed?")
        if st.form_submit_button("Save"):
            if finding.strip():
                with db:
                    db.execute("INSERT INTO log VALUES(?,?,?,?)", (building, str(date), finding, action))
                st.success("Saved.")
            else:
                st.error("Please enter what you found.")
    st.dataframe(pd.read_sql("SELECT date, finding, action FROM log WHERE building=?", db, params=(building,)), hide_index=True)

else:
    fix = pd.Timestamp(st.date_input("Date of the fix", pd.Timestamp("2026-03-20")))
    before, after = data[data.timestamp < fix], data[data.timestamp >= fix]
    if before.empty or after.empty:
        st.warning("Choose a date that has readings both before and after it.")
    else:
        daily = lambda d: d[d.is_anomaly].excess_kwh.sum() / d.timestamp.dt.date.nunique()
        b, a = daily(before), daily(after)
        c = st.columns(3)
        c[0].metric("Extra per day before", f"{b:.0f} kWh")
        c[1].metric("Extra per day after", f"{a:.0f} kWh")
        c[2].metric("Difference per day", f"₹{(b - a) * tariff:,.0f}")
        st.caption(f"Based on {after.timestamp.dt.date.nunique()} days after the fix. Weather is not yet accounted for.")
