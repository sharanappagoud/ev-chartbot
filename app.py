import streamlit as st
import pandas as pd
import joblib
import time
import random
import numpy as np

# --- App Configuration ---
st.set_page_config(
    page_title="EV Range Predictor",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="collapsed"
)

@st.cache_resource
def load_model():
    return joblib.load("ev_range_predictor_reduced.pkl")

model = load_model()

# --- Sidebar: extra controls ---
with st.sidebar:
    st.header("Settings")
    battery_capacity_kwh = st.slider("Battery capacity (kWh)", 20, 120, 40)
    st.markdown("---")
    st.markdown("#### About\nEV Range Predictor built with Streamlit. Adjust inputs and press Predict to estimate range.")

# --- Professional Modern CSS (Dark Theme Only) ---
def inject_css():
    st.markdown("""
    <style>
        .main {
            background-color: #0B1220;
            color: #FFFFFF;
            font-family: 'Inter', sans-serif;
        }

        .hero, .section-title, .stMetric, p, span, div {
            color: #FFFFFF !important;
        }

        .hero-title {
            font-size: 2.5rem;
            font-weight: 700;
            color: #7DD3FC !important;
            margin-bottom: 1rem;
        }

        .hero-subtitle {
            font-size: 1.1rem;
            color: #BFDBFE !important;
            margin-bottom: 2rem;
        }

        .section-title {
            font-size: 1.3rem;
            font-weight: 600;
            color: #7DD3FC !important;
            margin-bottom: 1rem;
        }

        .stButton>button {
            background-color: #0369A1;
            color: #FFFFFF;
            border-radius: 6px;
            font-weight: 600;
            border: none;
            padding: 0.6rem 1.4rem;
            transition: background 0.2s ease, transform 0.15s ease;
        }

        .stButton>button:hover {
            background-color: #075985;
            transform: scale(1.02);
        }

        .stAlert>div {
            color: #000000 !important;
            font-weight: 500;
        }

        .footer {
            text-align: center;
            font-size: 12px;
            margin-top: 50px;
            color: #BFDBFE;
        }
    </style>
    """, unsafe_allow_html=True)

# Inject dark theme CSS
inject_css()

# --- Hero Section ---
st.markdown("""
<div class="hero" style="text-align: center; padding: 2rem 0;">
    <div class="hero-title">⚡ EV Vehicle Range Predictor 🚗</div>
    <div class="hero-subtitle">
        Estimate your electric vehicle's driving range instantly.  
        Adjust speed, terrain, and weather to see how they affect performance and battery life.
    </div>
</div>
""", unsafe_allow_html=True)

# --- Layout ---
col1, col2, col3 = st.columns([1.2, 2.3, 1.2])

# LEFT PANEL – EV Insights
with col1:
    st.markdown("<div class='section-title'>⚙️ EV Insights</div>", unsafe_allow_html=True)
    st.markdown("""
    - Typical Battery Capacity: **40–75 kWh**  
    - Average Driving Range: **300–500 km**  
    - Charging Time: **30–60 minutes**  
    - Optimal Temperature: **20–25°C**  
    - Efficiency improves with **moderate speeds**
    """)

    st.markdown("<div class='section-title'>💡 Smart Driving Tip</div>", unsafe_allow_html=True)
    tips = [
        "Keep tire pressure optimal to maximize efficiency.",
        "Avoid harsh acceleration for longer range.",
        "Preheat or precool your EV while charging.",
        "Use regenerative braking effectively in traffic.",
        "Plan routes that avoid steep inclines."
    ]
    st.markdown(f"✅ {random.choice(tips)}")

# CENTER PANEL – Main Prediction Form
with col2:
    st.markdown("<div class='section-title'>🧩 Input Parameters</div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        SoC = st.number_input("State of Charge (%)", 0.0, 100.0, 80.0)
        Speed = st.number_input("Speed (Km/h)", 0.0, 200.0, 60.0)
        Temperature = st.number_input("Temperature (°C)", -20.0, 60.0, 25.0)
        Terrain = st.selectbox("Terrain Type", ["Flat", "Hilly"])
    with c2:
        Braking = st.number_input("Braking (m/s²)", 0.0, 10.0, 0.5)
        Acceleration = st.number_input("Acceleration (m/s²)", 0.0, 10.0, 1.0)
        Weather = st.selectbox("Weather Condition", ["Normal", "Hot", "Cold", "Rainy"])
        Prev_SoC = st.number_input("Previous SoC (%)", 0.0, 100.0, 85.0)

    st.markdown("<br>", unsafe_allow_html=True)
    predict_btn = st.button("🚀 Predict Range")

    if predict_btn:
        input_data = pd.DataFrame([{
            "SoC": SoC,
            "Speed (Km/h)": Speed,
            "Temperature": Temperature,
            "Terrain": Terrain,
            "Braking (m/s²)": Braking,
            "Acceleration (m/s²)": Acceleration,
            "Weather": Weather,
            "Prev_SoC": Prev_SoC
        }])

        with st.spinner("Calculating optimal range..."):
            time.sleep(1)
            predicted_SoC = model.predict(input_data)[0]

            def energy_rate(speed, terrain, weather):
                rate = 0.15
                if speed <= 50:
                    rate = 0.12
                elif speed > 80:
                    rate = 0.18
                if terrain == "Hilly":
                    rate *= 1.2
                if weather == "Hot":
                    rate *= 1.1
                return rate

            rate = energy_rate(Speed, Terrain, Weather)
            remaining_energy_kwh = (predicted_SoC / 100) * battery_capacity_kwh
            predicted_range_km = remaining_energy_kwh / rate

        st.markdown("<div class='section-title'>📊 Prediction Results</div>", unsafe_allow_html=True)
        colA, colB = st.columns(2)
        with colA:
            st.metric("Predicted SoC (%)", f"{predicted_SoC:.2f}")
        with colB:
            st.metric("Estimated Range (km)", f"{predicted_range_km:.1f}")

        st.markdown(f"""
        **Remaining Battery Energy:** {remaining_energy_kwh:.2f} kWh  
        **Energy Consumption Rate:** {rate:.3f} kWh/km
        """)

        # Range vs speed chart
        speeds = np.arange(20, 131, 10)
        ranges = []
        for s in speeds:
            r = energy_rate(s, Terrain, Weather)
            remaining = (predicted_SoC / 100) * battery_capacity_kwh
            ranges.append(remaining / r)

        df_chart = pd.DataFrame({"speed_kmh": speeds, "estimated_range_km": ranges}).set_index("speed_kmh")
        st.line_chart(df_chart)

        # ✅ Success message with black text
        st.success("✅ Prediction complete! Check metrics and chart above.")

# RIGHT PANEL – Quick Stats
with col3:
    st.markdown("<div class='section-title'>📈 Quick Stats</div>", unsafe_allow_html=True)
    st.markdown("""
    - **Energy Efficiency:** 91%  
    - **Charging Infrastructure:** 82% coverage  
    - **Top Efficient Models:** Model 3, Kona, Leaf  
    - **Avg User Range:** 412 km  
    """)

# --- Footer --- 
st.markdown("<div class='footer'>© 2025 EV Predictor | Powered by Streamlit</div>", unsafe_allow_html=True)
