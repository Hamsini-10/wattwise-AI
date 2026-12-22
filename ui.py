import plotly.graph_objects as go
import streamlit as st

CSS = """<style>
.block-container{padding-top:2.5rem}
[data-testid="stMetric"]{background:linear-gradient(145deg,#244A31,#1A3524);border:1px solid #35603F;border-radius:18px;padding:18px}
[data-testid="stMetricValue"]{color:#C5E65A}
.hero{background:linear-gradient(100deg,#1E3D28,#11291B);border-left:6px solid #C5E65A;border-radius:14px;padding:16px 22px;margin-bottom:16px}
.hero h2{margin:0;padding:0}.hero span{color:#B9C9BD}
</style>"""

def setup():
    st.markdown(CSS, unsafe_allow_html=True)
    st.logo("logo.svg", size="large")

def hero(title, text):
    st.markdown(f'<div class="hero"><h2>{title}</h2><span>{text}</span></div>', unsafe_allow_html=True)

def waste_map(data):
    """Signature view: every hour of every day; bright squares are unusual use."""
    d = data.assign(day=data.timestamp.dt.date, extra=data.excess_kwh.where(data.is_anomaly, 0))
    grid = d.pivot_table(index="hour" if "hour" in d else d.timestamp.dt.hour, columns="day", values="extra")
    fig = go.Figure(go.Heatmap(z=grid.values, x=grid.columns, y=grid.index, zmin=0,
                    colorscale=[[0, "#1E3D28"], [0.5, "#F2B134"], [1, "#FF5A3C"]], colorbar_title="Extra kWh"))
    fig.update_layout(title="Waste map: when is energy leaking?", yaxis_title="Hour of day", height=360,
                      paper_bgcolor="rgba(0,0,0,0)", font_color="#FFFFFF")
    st.plotly_chart(fig, theme=None)
