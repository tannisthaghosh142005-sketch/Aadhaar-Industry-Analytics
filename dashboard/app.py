import streamlit as st
import pandas as pd
import plotly.express as px

st.markdown("""
<style>
body {
    background-color: #f5f7fb;
}
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f3c4c, #1e88e5);
    color: white;
}
[data-testid="stHeader"] {
    background-color: #0f3c4c;
}
h1, h2, h3, h4 {
    color: #ffffff;
}
</style>
""", unsafe_allow_html=True)


df = pd.read_csv("data/processed/aadhaar_final.csv")

# Risk Engine
df["risk_score"] = (
    0.4*df["enrolment_growth"] +
    0.3*df["biometric_update_ratio"] +
    0.2*df["demographic_update_ratio"] +
    0.1*df["lifecycle_pressure"]
)

st.set_page_config(layout="wide")
st.title("UIDAI National Decision Intelligence Command Center")

# Sidebar
st.sidebar.header("Policy Simulator")
state = st.sidebar.selectbox("State", sorted(df.state.unique()))
capacity_boost = st.sidebar.slider("Increase Biometric Capacity (%)", 0,50,15)

view = df[df.state==state].copy()
view["improved_risk"] = view["risk_score"] * (1 - capacity_boost/100)

# KPIs
c1,c2,c3,c4 = st.columns(4)
c1.metric("Total Enrolments", int(view.total_enrolment.sum()))
c2.metric("Forecast Demand", int(view.forecast_enrolment.sum()))
c3.metric("High Risk Districts", int((view.risk_score>view.risk_score.quantile(0.9)).sum()))
c4.metric("Risk Reduction %", f"{int(capacity_boost*0.6)}%")

# State Coordinates (for map plotting)
state_coords = {
    "Andhra Pradesh": [15.9129, 79.74],
    "Arunachal Pradesh": [28.218, 94.7278],
    "Assam": [26.2006, 92.9376],
    "Bihar": [25.0961, 85.3131],
    "Chhattisgarh": [21.2787, 81.8661],
    "Delhi": [28.7041, 77.1025],
    "Goa": [15.2993, 74.124],
    "Gujarat": [22.2587, 71.1924],
    "Haryana": [29.0588, 76.0856],
    "Himachal Pradesh": [31.1048, 77.1734],
    "Jharkhand": [23.6102, 85.2799],
    "Karnataka": [15.3173, 75.7139],
    "Kerala": [10.8505, 76.2711],
    "Madhya Pradesh": [22.9734, 78.6569],
    "Maharashtra": [19.7515, 75.7139],
    "Odisha": [20.9517, 85.0985],
    "Punjab": [31.1471, 75.3412],
    "Rajasthan": [27.0238, 74.2179],
    "Tamil Nadu": [11.1271, 78.6569],
    "Telangana": [18.1124, 79.0193],
    "Uttar Pradesh": [26.8467, 80.9462],
    "Uttarakhand": [30.0668, 79.0193],
    "West Bengal": [22.9868, 87.855]
}

# India Risk Map (Colourful & Working)

state_risk = df.groupby("state")["risk_score"].mean().reset_index()

state_risk["lat"] = state_risk["state"].map(lambda x: state_coords.get(x,[None,None])[0])
state_risk["lon"] = state_risk["state"].map(lambda x: state_coords.get(x,[None,None])[1])
state_risk = state_risk.dropna()

fig = px.scatter_geo(
    state_risk,
    lat="lat",
    lon="lon",
    color="risk_score",
    size="risk_score",
    color_continuous_scale="Turbo",
    title="India Aadhaar Operational Risk Heatmap",
    scope="asia"
)

fig.update_geos(center=dict(lat=22, lon=79), projection_scale=5)

st.plotly_chart(fig, use_container_width=True)

# ------------------ VISUAL 1: Risk Trend ------------------
st.subheader("National Risk Trend Over Time")
st.line_chart(df.groupby("year_month")["risk_score"].mean())

# ------------------ VISUAL 2: Forecast vs Reality ------------------
st.subheader("Forecast vs Current Enrolment")
st.line_chart(view.groupby("year_month")[["total_enrolment","forecast_enrolment"]].sum())

# ------------------ VISUAL 3: Update Pressure ------------------
st.subheader("Update Pressure Distribution")
st.bar_chart(view.groupby("district")["lifecycle_pressure"].mean().sort_values(ascending=False).head(10))

# ------------------ VISUAL 4: Failure Hotspots ------------------
st.subheader("Failure Hotspots")
st.dataframe(view[view.anomaly==-1][["district","year_month","risk_score","forecast_enrolment"]].head(20))

st.subheader("Policy Impact Simulation")
st.area_chart(pd.DataFrame({
    "Current Risk": view.groupby("year_month")["risk_score"].mean(),
    "Post Intervention Risk": view.groupby("year_month")["improved_risk"].mean()
}))



# Forecast vs Capacity
st.subheader("Forecast vs Capacity Pressure")
st.line_chart(view.groupby("year_month")[["total_enrolment","forecast_enrolment"]].sum())

# District Drilldown
st.subheader("District Risk Drilldown")
st.dataframe(view.sort_values("risk_score",ascending=False)[["district","year_month","risk_score","forecast_enrolment"]].head(20))

# Action Engine
st.subheader("Policy Recommendation Engine")
st.markdown(f"""
**Deploy mobile enrolment vans to {state}**  
Estimated impact: **{int(capacity_boost*0.6)}% reduction in operational risk**  
Target districts selected automatically based on risk engine.
""")

