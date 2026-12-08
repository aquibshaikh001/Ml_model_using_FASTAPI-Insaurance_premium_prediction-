import streamlit as st
import requests

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION & CUSTOM STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="InsureAI | Premium Category Predictor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.main {
    background-color: #f8f9fa;
}
.stButton>button {
    width: 100%;
    border-radius: 8px;
    height: 3em;
    background-color: #2563eb;
    color: white;
    font-weight: 600;
    border: none;
    transition: all 0.3s ease;
}
.stButton>button:hover {
    background-color: #1d4ed8;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
}
.result-box {
    padding: 25px;
    border-radius: 12px;
    text-align: center;
    margin-top: 15px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.08);
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. DATA LISTS & HELPER LOGIC
# ---------------------------------------------------------
TIER_1_CITIES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune"]
TIER_2_CITIES = [
    "Jaipur", "Chandigarh", "Indore", "Lucknow", "Patna", "Ranchi", "Visakhapatnam", "Coimbatore",
    "Bhopal", "Nagpur", "Vadodara", "Surat", "Rajkot", "Jodhpur", "Raipur", "Amritsar", "Varanasi",
    "Agra", "Dehradun", "Mysore", "Jabalpur", "Guwahati", "Thiruvananthapuram", "Ludhiana", "Nashik",
    "Allahabad", "Udaipur", "Aurangabad", "Hubli", "Belgaum", "Salem", "Vijayawada", "Tiruchirappalli",
    "Bhavnagar", "Gwalior", "Dhanbad", "Bareilly", "Aligarh", "Gaya", "Kozhikode", "Warangal",
    "Kolhapur", "Bilaspur", "Jalandhar", "Noida", "Guntur", "Asansol", "Siliguri"
]

OCCUPATION_MAP = {
    "Private Job": "private_job",
    "Government Job": "government_job",
    "Business Owner": "business_owner",
    "Freelancer": "freelancer",
    "Student": "student",
    "Retired": "retired",
    "Unemployed": "unemployed"
}

def calculate_preview_features(age, weight, height, smoker, city):
    bmi = weight / (height ** 2)
    
    if smoker and bmi > 30:
        lifestyle_risk = "High"
    elif smoker or bmi > 27:
        lifestyle_risk = "Medium"
    else:
        lifestyle_risk = "Low"
        
    if age < 25:
        age_group = "Young (<25)"
    elif age < 45:
        age_group = "Adult (25-44)"
    elif age < 60:
        age_group = "Middle Age (45-59)"
    else:
        age_group = "Senior (60+)"
        
    if city in TIER_1_CITIES:
        city_tier = "Tier 1"
    elif city in TIER_2_CITIES:
        city_tier = "Tier 2"
    else:
        city_tier = "Tier 3"
        
    return bmi, lifestyle_risk, age_group, city_tier

# ---------------------------------------------------------
# 3. SIDEBAR
# ---------------------------------------------------------
with st.sidebar:
    st.image("https://flaticon.com", width=65)
    st.title("InsureAI Engine")
    st.markdown("Predict insurance premium tiers using your Random Forest ML pipeline.")
    
    st.divider()
    st.subheader("⚙️ Backend Configuration")
    api_url = st.text_input(
        "FastAPI Endpoint URL", 
        value="http://127.0.0",
        help="Ensure your FastAPI server is running on this address."
    )
    
    st.divider()
    st.subheader("📊 Model Architecture")
    st.info(
        "**Algorithm:** Random Forest Classifier\n\n"
        "**Validation Accuracy:** 90.0%\n\n"
        "**Engineered Features:** BMI, Age Group, Lifestyle Risk, City Tier"
    )

# ---------------------------------------------------------
# 4. MAIN HEADER
# ---------------------------------------------------------
st.title("🛡️ Insurance Premium Category Predictor")
st.markdown("Enter the applicant's demographic, health, and financial details below to evaluate their insurance premium risk category.")
st.write("")

# ---------------------------------------------------------
# 5. INPUT FORM SECTION
# ---------------------------------------------------------
col_left, col_right = st.columns([1.3, 1], gap="large")

with col_left:
    st.subheader("📋 Applicant Profile")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            age = st.number_input(
                "Age (Years)", 
                min_value=1, max_value=119, value=30, step=1,
                help="Must be between 1 and 119."
            )
        with c2:
            income_lpa = st.number_input(
                "Annual Income (LPA)", 
                min_value=0.1, max_value=500.0, value=12.5, step=0.5,
                help="Annual salary in Lakhs Per Annum (must be > 0)."
            )

        c3, c4 = st.columns(2)
        with c3:
            weight = st.number_input(
                "Weight (kg)", 
                min_value=1.0, max_value=300.0, value=70.0, step=0.5,
                help="Weight in kilograms (must be > 0)."
            )
        with c4:
            height = st.number_input(
                "Height (meters)", 
                min_value=0.50, max_value=2.49, value=1.72, step=0.01,
                help="Height in meters (e.g., 1.75m). Must be less than 2.5m."
            )

        c5, c6 = st.columns(2)
        with c5:
            occupation_label = st.selectbox(
                "Occupation", 
                options=list(OCCUPATION_MAP.keys())
            )
            occupation_val = OCCUPATION_MAP[occupation_label]
            
        with c6:
            all_known_cities = sorted(TIER_1_CITIES + TIER_2_CITIES)
            city_choice = st.selectbox(
                "City", 
                options=["-- Type Custom City (Tier 3) --"] + all_known_cities,
                index=all_known_cities.index("Mumbai") + 1
            )

        if city_choice == "-- Type Custom City (Tier 3) --":
            city = st.text_input("Enter City Name", value="Kochi")
        else:
            city = city_choice

        st.write("")
        smoker = st.toggle("Applicant is a Smoker", value=False)

    st.write("")
    predict_btn = st.button("🚀 Predict Premium Category")

# ---------------------------------------------------------
# 6. LIVE COMPUTED FEATURES & PREDICTION OUTPUT
# ---------------------------------------------------------
with col_right:
    st.subheader("🧠 Live Computed Features")
    st.caption("These values are automatically derived from your inputs before hitting the ML model:")
    
    bmi, lifestyle_risk, age_group, city_tier = calculate_preview_features(
        age, weight, height, smoker, city
    )
    
    m1, m2 = st.columns(2)
    with m1:
        st.metric(label="Calculated BMI", value=f"{bmi:.2f}")
        st.metric(label="Age Group", value=age_group)
    with m2:
        st.metric(label="Lifestyle Risk", value=lifestyle_risk)
        st.metric(label="City Classification", value=city_tier)

    st.divider()
    st.subheader("🎯 Prediction Result")

    if predict_btn:
        if not city.strip():
            st.warning("⚠️ Please enter a valid city name.")
        else:
            payload = {
                "age": int(age),
                "weight": float(weight),
                "height": float(height),
                "income_lpa": float(income_lpa),
                "smoker": bool(smoker),
                "city": city.strip(),
                "occupation": occupation_val
            }

            with st.spinner("Sending data to FastAPI & running Random Forest inference..."):
                try:
                    response = requests.post(api_url, json=payload, timeout=5)
                    
                    if response.status_code == 200:
                        result = response.json()
                        category = str(result.get("Prediction_category", "Unknown"))
                        
                        if category.lower() == "low":
                            bg_color, text_color, border_color, icon = "#dcfce7", "#166534", "#86efac", "✅"
                            desc = "Favorable risk profile. Eligible for standard/lower premium rates."
                        elif category.lower() == "medium":
                            bg_color, text_color, border_color, icon = "#fef9c3", "#854d0e", "#fde047", "⚠️"
                            desc = "Moderate risk factors detected. Standard underwriting applies."
                        else:
                            bg_color, text_color, border_color, icon = "#fee2e2", "#991b1b", "#fca5a5", "🚨"
                            desc = "Elevated risk indicators. Higher premium tier recommended."

                        html_card = f"""
<div class="result-box" style="background-color: {bg_color}; border: 2px solid {border_color}; color: {text_color};">
    <h4 style="margin:0; font-weight:500;">Predicted Premium Category</h4>
    <h1 style="margin:10px 0; font-size: 2.8rem;">{icon} {category.upper()}</h1>
    <p style="margin:0; font-size: 0.95rem;">{desc}</p>
</div>
"""
                        st.markdown(html_card, unsafe_allow_html=True)

                        with st.expander("🔍 View Raw JSON Payload & API Response"):
                            st.json({"request_payload": payload, "api_response": result})
                            
                    else:
                        st.error(f"❌ API Error ({response.status_code}): {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error(
                        "🔌 **Connection Failed!** Could not reach the FastAPI server.\n\n"
                        "Make sure your FastAPI backend is running (`uvicorn app:app --reload`) before clicking Predict."
                    )
                except Exception as e:
                    st.error(f"❌ Unexpected error: {str(e)}")
    else:
        st.info("👈 Adjust the applicant details on the left and click **Predict Premium Category** to see the result.")
