import streamlit as st
import pandas as pd
import joblib

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Smart Net AI",
    page_icon="🌐",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0b1120, #111c35);
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background-color: #101a2d;
}

h1, h2, h3 {
    color: #e2e8f0;
}

.hero {
    background: linear-gradient(120deg, #172554, #164e63);
    padding: 28px;
    border-radius: 18px;
    border: 1px solid #334155;
    margin-bottom: 25px;
}

.hero h1 {
    color: #ffffff;
    font-size: 38px;
    margin-bottom: 8px;
}

.hero p {
    color: #cbd5e1;
    font-size: 16px;
}

[data-testid="stMetric"] {
    background-color: #172238;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #334155;
}

[data-testid="stMetricLabel"] {
    color: #94a3b8;
}

[data-testid="stMetricValue"] {
    color: #38bdf8;
}

.stButton button {
    background-color: #0284c7;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
    width: 100%;
}

.stButton button:hover {
    background-color: #0369a1;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# ---------------- LOAD MODEL AND DATA ----------------
try:
    model = joblib.load("models/congestion_model.pkl")
    df = pd.read_csv("dataset/mininet_traffic.csv")
except Exception as e:
    st.error(f"Unable to load project files: {e}")
    st.stop()

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>🌐 SMART NET AI</h1>
    <p>Machine Learning-Based Network Congestion Prediction</p>
    <p>Intelligent traffic analysis for improved network performance</p>
</div>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
st.sidebar.title("⚙️ Network Configuration")
st.sidebar.markdown("Adjust the network parameters below.")

bandwidth = st.sidebar.slider(
    "Bandwidth (Mbps)", 0.0, 20.0, 5.0
)

packet_rate = st.sidebar.slider(
    "Packet Rate (packets/sec)", 0, 1000, 500
)

latency = st.sidebar.slider(
    "Latency (ms)", 0.0, 200.0, 50.0
)

packet_loss = st.sidebar.slider(
    "Packet Loss (%)", 0.0, 10.0, 1.0
)

st.sidebar.info(
    "Change the parameters and click Predict to analyze the network."
)

# ---------------- INPUT DATA ----------------
input_data = pd.DataFrame({
    "bandwidth": [bandwidth],
    "packet_rate": [packet_rate],
    "latency": [latency],
    "packet_loss": [packet_loss]
})

# ---------------- NETWORK METRICS ----------------
st.subheader("📊 Network Traffic Parameters")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Bandwidth", f"{bandwidth} Mbps")
col2.metric("Packet Rate", f"{packet_rate} packets/sec")
col3.metric("Latency", f"{latency} ms")
col4.metric("Packet Loss", f"{packet_loss}%")

st.divider()

# ---------------- PREDICTION ----------------
st.subheader("🔍 Congestion Analysis")

if st.button("🚀 Predict Network Congestion"):

    prediction = model.predict(input_data)[0]

    probabilities = model.predict_proba(input_data)[0]
    confidence = max(probabilities) * 100

    if prediction == 1:
        st.error("⚠️ NETWORK CONGESTION PREDICTED")
        st.write(
            "The network may experience performance degradation."
        )
    else:
        st.success("✅ NORMAL NETWORK CONDITION")
        st.write(
            "The network appears to be operating under normal conditions."
        )

    st.metric(
        "Prediction Confidence",
        f"{confidence:.2f}%"
    )

    st.progress(int(confidence))

st.caption(
    "Prediction confidence represents the model's confidence "
    "for the selected input, not guaranteed real-world accuracy."
)

st.divider()

# ---------------- DATASET PREVIEW ----------------
st.subheader("📁 Mininet Traffic Dataset")

st.write(
    "Preview of the network traffic measurements collected through Mininet."
)

st.dataframe(
    df,
    width="stretch"
)

# ---------------- CONGESTION DISTRIBUTION ----------------
if "congestion" in df.columns:

    st.subheader("📈 Congestion Distribution")

    distribution = (
        df["congestion"]
        .astype(str)
        .value_counts()
        .rename_axis("Congestion Level")
        .reset_index(name="Samples")
    )

    st.bar_chart(
        distribution.set_index("Congestion Level"),
        width="stretch"
    )

# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "Smart Net AI | Machine Learning | Mininet | Random Forest"
)
