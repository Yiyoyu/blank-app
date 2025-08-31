import streamlit as st
import pandas as pd
import random
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Marbin Monitoring System", 
    layout="wide",
)

# Custom CSS for styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 8px;
        margin-bottom: 15px;
    }
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 8px;
    }
    .status-good { background-color: #2ecc71; }
    .status-warning { background-color: #f39c12; }
    .status-critical { background-color: #e74c3c; }
    .small-text { font-size: 12px; }
</style>
""", unsafe_allow_html=True)

# Initialize session state for editable values
if 'fill_level' not in st.session_state:
    st.session_state.fill_level = 45
if 'battery_level' not in st.session_state:
    st.session_state.battery_level = 85
if 'battery_voltage' not in st.session_state:
    st.session_state.battery_voltage = 3.8

# --- Generate Fake Data ---
def generate_fake_data():
    data = []
    base_time = datetime.now() - timedelta(hours=3)
    
    for i in range(5):
        data.append({
            "timestamp": (base_time + timedelta(minutes=i*30)),
            "fill_level": st.session_state.fill_level + random.randint(-5, 5),
            "battery_level": st.session_state.battery_level + random.randint(-2, 2),
            "battery_voltage": st.session_state.battery_voltage + random.uniform(-0.1, 0.1),
            "lat": 5.9780,
            "lon": 116.0750,
            "bin_id": "MB-SEASIDE-01"
        })
    return pd.DataFrame(data)

# --- Data Loading ---
@st.cache_data(ttl=300)
def load_data():
    return generate_fake_data()

# --- Layout ---
st.title("Marbin Monitoring and Control Panel")

# Control panel for modifying values
with st.sidebar:
    st.header("Control Panel")
    st.session_state.fill_level = st.slider("Fill Level (%)", 0, 100, st.session_state.fill_level)
    st.session_state.battery_level = st.slider("Battery Level (%)", 0, 100, st.session_state.battery_level)
    st.session_state.battery_voltage = st.slider("Battery Voltage (V)", 3.0, 4.2, st.session_state.battery_voltage, 0.1)
    
    if st.button("Apply Changes"):
        st.cache_data.clear()
        st.rerun()

# Load data
df = load_data()
latest = df.iloc[-1]

# Determine status indicators
fill_status = "status-good" if latest['fill_level'] < 80 else "status-warning" if latest['fill_level'] < 90 else "status-critical"
battery_status = "status-good" if latest['battery_level'] > 30 else "status-warning" if latest['battery_level'] > 20 else "status-critical"

# Create columns
left, right = st.columns([1.5, 1])

# Left: Map + Trends
with left:
    st.subheader("Bin Location")
    
    # Map with bin positioned in the sea
    map_df = df[["lat", "lon", "fill_level"]].copy()
    st.map(map_df, zoom=10, use_container_width=True)
    
    # Display coordinates
    st.write(f"Latitude: {latest['lat']:.6f}, Longitude: {latest['lon']:.6f}")
    
    # Trends
    st.subheader("Trends")
    
    tab1, tab2 = st.tabs(["Fill Level", "Battery Level"])
    
    with tab1:
        chart_data = df.set_index("timestamp")[["fill_level"]]
        st.line_chart(chart_data, use_container_width=True)
    
    with tab2:
        chart_data = df.set_index("timestamp")[["battery_level"]]
        st.line_chart(chart_data, use_container_width=True)

# Right: Metrics and controls
with right:
    st.subheader("Status Metrics")
    
    # Create a more compact layout for metrics
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Fill Level", f"{latest['fill_level']}%", 
                 delta=None, help="Current fill level of the bin")
    
    with col2:
        st.metric("Battery Level", f"{latest['battery_level']}%", 
                 delta=None, help="Current battery level")
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.metric("Voltage", f"{latest['battery_voltage']:.2f}V", 
                 delta=None, help="Current battery voltage")
    
    with col4:
        st.metric("Last Update", latest["timestamp"].strftime("%H:%M"), 
                 delta=None, help="Time of last data transmission")
    
    # Status indicators
    st.markdown("**Status Indicators**")
    
    st.markdown(f'<span class="status-indicator {fill_status}"></span> Fill Level: {"Good" if fill_status == "status-good" else "Warning" if fill_status == "status-warning" else "Critical"}', 
                unsafe_allow_html=True)
    
    st.markdown(f'<span class="status-indicator {battery_status}"></span> Battery: {"Good" if battery_status == "status-good" else "Warning" if battery_status == "status-warning" else "Critical"}', 
                unsafe_allow_html=True)
    
    # Recent data
    st.subheader("Recent Data")
    display_df = df[["timestamp", "fill_level", "battery_level", "battery_voltage"]].copy()
    display_df["timestamp"] = display_df["timestamp"].dt.strftime("%H:%M")
    display_df = display_df.rename(columns={
        "battery_level": "Battery %",
        "battery_voltage": "Voltage (V)",
        "fill_level": "Fill %"
    })
    st.dataframe(
        display_df.sort_values("timestamp", ascending=False).head(3),
        use_container_width=True,
        hide_index=True
    )
    
    # Refresh button
    if st.button("Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    
    st.markdown("<p class='small-text'>Data refreshes automatically every 5 minutes</p>", unsafe_allow_html=True)
