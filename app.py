
import os
import requests
import streamlit as st
from datetime import date

try:
    from ai_agent import crop_recommendation
except Exception:
    crop_recommendation = None


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AgroPilot AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = os.getenv(
    "API_URL",
    "https://agropilot-ai.onrender.com"
).rstrip("/")

TIMEOUT = 30


# ==========================================
# PREMIUM DARK THEME
# ==========================================

st.markdown("""
<style>
/* Main background */
.stApp {
    background: #101a16;
    color: #e6f2e9;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* General text */
.stApp, .stApp p, .stApp label,
.stApp span, .stApp li {
    color: #dce9df;
}

h1, h2, h3, h4 {
    color: #b8f28b !important;
    font-weight: 700 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #14271e, #0d1914);
    border-right: 1px solid #294b36;
}

[data-testid="stSidebar"] * {
    color: #e4f3e8 !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2 {
    color: #b8f28b !important;
}

/* Sidebar navigation */
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: #1b3025;
    padding: 10px 13px;
    border-radius: 9px;
    margin-bottom: 5px;
    border: 1px solid transparent;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #294b36;
    border-color: #6cae65;
}

/* Hero section */
.hero {
    background: linear-gradient(120deg, #163b29, #245d3b, #367c49);
    padding: 32px;
    border-radius: 20px;
    border: 1px solid #4b8956;
    margin-bottom: 28px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
}

.hero h1 {
    color: #d4ffb5 !important;
    font-size: 38px !important;
    margin-bottom: 8px;
}

.hero p {
    color: #e2f5e5 !important;
    font-size: 16px;
}

/* Buttons */
div.stButton > button,
div.stFormSubmitButton > button {
    width: 100%;
    min-height: 45px;
    border-radius: 11px;
    border: 1px solid #57965e;
    background: linear-gradient(120deg, #276b3d, #39864c);
    color: white !important;
    font-weight: 650;
    transition: 0.2s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: linear-gradient(120deg, #39864c, #58a85e);
    border-color: #a8e68c;
    color: white !important;
    transform: translateY(-1px);
}

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1b3025, #203b2b);
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #355d40;
    box-shadow: 0 5px 15px rgba(0,0,0,0.15);
}

[data-testid="stMetricLabel"] {
    color: #b8d8bd !important;
}

[data-testid="stMetricValue"] {
    color: #c6f59c !important;
}

/* Forms and containers */
[data-testid="stForm"] {
    background: #17271f;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #35543d;
}

/* Inputs */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
[data-baseweb="select"] > div {
    background-color: #20352a !important;
    color: #f1f8f2 !important;
    border: 1px solid #42694b !important;
    border-radius: 9px !important;
}

.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus {
    border-color: #a8e68c !important;
}

/* Select dropdown */
[data-baseweb="popover"],
[data-baseweb="menu"] {
    background: #20352a !important;
}

[data-baseweb="menu"] * {
    color: #f1f8f2 !important;
}

/* Date picker */
[data-testid="stDateInput"] input {
    background: #20352a !important;
    color: white !important;
}

/* Tables */
[data-testid="stDataFrame"] {
    border: 1px solid #35543d;
    border-radius: 12px;
    overflow: hidden;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #17271f;
    border: 1px dashed #57965e;
    border-radius: 13px;
    padding: 12px;
}

/* Alerts */
[data-testid="stAlert"] {
    background: #20352a;
    border: 1px solid #42694b;
    border-radius: 12px;
}

/* Divider */
hr {
    border-color: #35543d !important;
}

/* Captions */
.stCaption, [data-testid="stCaptionContainer"] {
    color: #a8c5ad !important;
}

/* Links */
a {
    color: #b8f28b !important;
}

/* Mobile responsive */
@media (max-width: 640px) {
    .block-container {
        padding: 1rem 0.8rem 2rem 0.8rem;
    }

    .hero {
        padding: 20px;
        border-radius: 14px;
    }

    .hero h1 {
        font-size: 27px !important;
    }

    [data-testid="stMetric"] {
        padding: 12px;
    }
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# API FUNCTIONS
# ==========================================

def api_get(endpoint):
    response = requests.get(
        f"{API_URL}{endpoint}",
        timeout=TIMEOUT
    )
    response.raise_for_status()
    return response.json()


def api_post(endpoint, data):
    response = requests.post(
        f"{API_URL}{endpoint}",
        json=data,
        timeout=TIMEOUT
    )
    response.raise_for_status()
    return response.json()


def api_upload_photo(endpoint, form_data, uploaded_file):
    files = {
        "photo": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type
        )
    }

    response = requests.post(
        f"{API_URL}{endpoint}",
        data=form_data,
        files=files,
        timeout=TIMEOUT
    )
    response.raise_for_status()
    return response.json()


def show_api_error(error):
    st.error(f"Backend error: {error}")
    st.info(
        "Backend service running-a irukka nu check pannunga. "
        "Konjam neram kazhithu retry pannalam."
    )


def load_farmers():
    return api_get("/farmers")


def load_crops():
    return api_get("/crops")


def crop_dropdown(crops):
    return {
        f"{crop['crop_name']} (ID: {crop['id']})": crop["id"]
        for crop in crops
    }


def farmer_dropdown(farmers):
    return {
        f"{farmer['name']} (ID: {farmer['id']})": farmer["id"]
        for farmer in farmers
    }


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🌱 AgroPilot AI</h1>
    <p><b>SMART FARMING LIFECYCLE MANAGEMENT</b></p>
    <p>From Seed to Harvest – Every Day, Every Expense, Every Decision.</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.markdown("# 🌱 AgroPilot AI")
st.sidebar.caption("SMART FARMING PLATFORM")
st.sidebar.divider()

language = st.sidebar.selectbox(
    "🌐 Choose Language",
    ["English", "Tamil"]
)

st.sidebar.markdown("### MENU")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Farmers",
        "Crops",
        "Growth Tracking",
        "Crop Photo Upload",
        "AI Recommendation",
        "Expenses",
        "Investment",
        "Harvest & Profit"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()
st.sidebar.markdown("🌿 **AgroPilot AI**")
st.sidebar.caption("Smart Farming | Version 1.0")

if language == "Tamil":
    st.sidebar.info(
        "தமிழ் மொழி தேர்வு செய்யப்பட்டுள்ளது. "
        "தற்போதைய படிவங்கள் சில ஆங்கிலத்தில் இருக்கலாம்."
    )


# ==========================================
# DASHBOARD
# ==========================================

if menu == "Dashboard":

    st.header("📊 Farm Dashboard")
    st.caption("Your farming activities at a glance.")

    try:
        farmers = load_farmers()
        crops = load_crops()
        expenses = api_get("/expenses")

        col1, col2, col3 = st.columns(3)

        col1.metric("👨‍🌾 Total Farmers", len(farmers))
        col2.metric("🌾 Total Crops", len(crops))
        col3.metric("💰 Expense Entries", len(expenses))

        st.divider()
        st.subheader("🌾 Recent Registered Crops")

        if crops:
            st.dataframe(
                crops,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No crops registered yet.")

        st.subheader("💰 Recent Expenses")

        if expenses:
            st.dataframe(
                expenses,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No expenses recorded yet.")

        if st.button("🔄 Refresh Dashboard"):
            st.rerun()

    except requests.exceptions.RequestException as e:
        show_api_error(e)


# ==========================================
# FARMERS
# ==========================================

elif menu == "Farmers":

    st.header("👨‍🌾 Farmer Management")
    st.caption("Register and manage your farmers.")

    with st.form("farmer_form"):

        name = st.text_input("Farmer Name")
        phone = st.text_input("Phone Number")
        village = st.text_input("Village")

        farmer_language = st.selectbox(
            "Preferred Language",
            ["Tamil", "English"]
        )

        submit = st.form_submit_button("➕ Register Farmer")

        if submit:

            if not name.strip() or not phone.strip() or not village.strip():
                st.warning("Please fill all fields.")

            else:
                data = {
                    "name": name.strip(),
                    "phone": phone.strip(),
                    "village": village.strip(),
                    "language": farmer_language
                }

                try:
                    api_post("/farmers", data)
                    st.success("Farmer registered successfully!")
                    st.rerun()

                except requests.exceptions.RequestException as e:
                    show_api_error(e)

    st.divider()
    st.subheader("📋 Registered Farmers")

    if st.button("Load Farmers"):

        try:
            farmers = load_farmers()

            if farmers:
                st.dataframe(
                    farmers,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No farmers registered yet.")

        except requests.exceptions.RequestException as e:
            show_api_error(e)


# ==========================================
# CROPS
# ==========================================

elif menu == "Crops":

    st.header("🌾 Crop Management")
    st.caption("Register and manage crop details.")

    try:
        farmers = load_farmers()

        if not farmers:
            st.warning("First register a farmer.")

        else:
            farmer_options = farmer_dropdown(farmers)

            with st.form("crop_form"):

                selected_farmer = st.selectbox(
                    "Select Farmer",
                    list(farmer_options.keys())
                )

                crop_name = st.selectbox(
                    "Crop Name",
                    [
                        "Paddy",
                        "Banana",
                        "Tomato",
                        "Groundnut",
                        "Sugarcane",
                        "Cotton",
                        "Maize",
                        "Other"
                    ]
                )

                planting_date = st.date_input(
                    "Planting Date",
                    value=date.today()
                )

                land_area = st.number_input(
                    "Land Area (Acres)",
                    min_value=0.1,
                    step=0.1
                )

                submit = st.form_submit_button("🌱 Register Crop")

                if submit:

                    data = {
                        "farmer_id": farmer_options[selected_farmer],
                        "crop_name": crop_name,
                        "planting_date": str(planting_date),
                        "land_area": land_area,
                        "land_unit": "Acres"
                    }

                    try:
                        api_post("/crops", data)
                        st.success("Crop registered successfully!")
                        st.rerun()

                    except requests.exceptions.RequestException as e:
                        show_api_error(e)

        st.divider()
        st.subheader("📋 Registered Crops")

        if st.button("Load Crops"):

            crops = load_crops()

            if crops:
                st.dataframe(
                    crops,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No crops registered yet.")

    except requests.exceptions.RequestException as e:
        show_api_error(e)


# ==========================================
# GROWTH TRACKING
# ==========================================

elif menu == "Growth Tracking":

    st.header("🌿 Crop Growth Tracking")
    st.caption("Monitor crop growth and health records.")

    try:
        crops = load_crops()

        if not crops:
            st.warning("Please register a crop first.")

        else:
            options = crop_dropdown(crops)

            with st.form("growth_form"):

                selected_crop = st.selectbox(
                    "Select Crop",
                    list(options.keys())
                )

                record_date = st.date_input(
                    "Record Date",
                    value=date.today()
                )

                height_cm = st.number_input(
                    "Plant Height (cm)",
                    min_value=0.0,
                    step=1.0
                )

                health_status = st.selectbox(
                    "Crop Health",
                    ["Good", "Moderate", "Needs Attention"]
                )

                notes = st.text_area("Growth Observations")

                submit = st.form_submit_button("💾 Save Growth Record")

                if submit:

                    data = {
                        "crop_id": options[selected_crop],
                        "record_date": str(record_date),
                        "height_cm": height_cm,
                        "health_status": health_status,
                        "notes": notes
                    }

                    try:
                        api_post("/growth", data)
                        st.success("Growth record saved!")
                        st.rerun()

                    except requests.exceptions.RequestException as e:
                        show_api_error(e)

        st.divider()
        st.subheader("📈 Growth History")

        if st.button("Load Growth Records"):

            records = api_get("/growth")

            if records:
                st.dataframe(
                    records,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No growth records available.")

    except requests.exceptions.RequestException as e:
        show_api_error(e)


# ==========================================
# CROP PHOTO UPLOAD
# ==========================================

elif menu == "Crop Photo Upload":

    st.header("📸 Crop Photo Upload")
    st.caption("Upload and view your crop photographs.")

    try:
        crops = load_crops()

        if not crops:
            st.warning("Please register a crop first.")

        else:
            options = crop_dropdown(crops)

            selected_crop = st.selectbox(
                "Select Crop",
                list(options.keys())
            )

            crop_id = options[selected_crop]

            record_date = st.date_input(
                "Photo Date",
                value=date.today()
            )

            uploaded_file = st.file_uploader(
                "Choose Crop Photo",
                type=["jpg", "jpeg", "png"]
            )

            if uploaded_file is not None:
                st.image(
                    uploaded_file,
                    caption="Selected Crop Photo",
                    use_container_width=True
                )

            if st.button("📤 Upload Photo"):

                if uploaded_file is None:
                    st.warning("Please select a photo.")

                else:
                    try:
                        api_upload_photo(
                            f"/crops/{crop_id}/photos",
                            {"record_date": str(record_date)},
                            uploaded_file
                        )

                        st.success("Crop photo uploaded successfully!")

                    except requests.exceptions.RequestException as e:
                        show_api_error(e)

            st.divider()
            st.subheader("📷 Crop Photo History")

            if st.button("View Photo History"):

                try:
                    photos = api_get(
                        f"/crops/{crop_id}/photos"
                    )

                    if photos:
                        for photo in photos:

                            st.write(
                                f"📅 Photo Date: {photo['record_date']}"
                            )

                            st.write(
                                f"File: {photo['filename']}"
                            )

                            image_url = (
                                f"{API_URL}/uploads/{photo['filename']}"
                            )

                            st.image(
                                image_url,
                                use_container_width=True
                            )

                            st.divider()

                    else:
                        st.info("No crop photos uploaded yet.")

                except requests.exceptions.RequestException as e:
                    show_api_error(e)

    except requests.exceptions.RequestException as e:
        show_api_error(e)


# ==========================================
# AI RECOMMENDATION
# ==========================================

elif menu == "AI Recommendation":

    st.header("🤖 AgroPilot AI Recommendation")
    st.caption("Get preliminary suggestions based on crop observations.")

    if crop_recommendation is None:
        st.error(
            "AI module could not be loaded. "
            "Please check ai_agent.py and its imports."
        )

    else:
        health_status = st.selectbox(
            "Crop Health",
            ["Good", "Moderate", "Needs Attention"]
        )

        height_cm = st.number_input(
            "Plant Height (cm)",
            min_value=0.0,
            step=1.0
        )

        notes = st.text_area("Crop Observations")

        if st.button("🤖 Get Recommendations"):

            try:
                recommendations = crop_recommendation(
                    health_status,
                    height_cm,
                    notes
                )

                st.subheader("🌱 Recommendations")

                if isinstance(recommendations, str):
                    st.info(recommendations)

                else:
                    for recommendation in recommendations:
                        st.info(recommendation)

                st.caption(
                    "These are preliminary suggestions. "
                    "Confirm crop health concerns with a qualified "
                    "agricultural expert."
                )

            except Exception as e:
                st.error(f"Recommendation error: {e}")


# ==========================================
# EXPENSE MANAGEMENT
# ==========================================

elif menu == "Expenses":

    st.header("💰 Farm Expense Management")
    st.caption("Track your farming expenses.")

    try:
        crops = load_crops()

        if not crops:
            st.warning("Please register a crop first.")

        else:
            options = crop_dropdown(crops)

            with st.form("expense_form"):

                selected_crop = st.selectbox(
                    "Select Crop",
                    list(options.keys())
                )

                expense_date = st.date_input(
                    "Expense Date",
                    value=date.today()
                )

                category = st.selectbox(
                    "Expense Category",
                    [
                        "Seeds",
                        "Fertilizer",
                        "Labour",
                        "Irrigation",
                        "Transport",
                        "Pesticides",
                        "Other"
                    ]
                )

                amount = st.number_input(
                    "Amount (₹)",
                    min_value=1.0,
                    step=100.0
                )

                description = st.text_input("Description")

                submit = st.form_submit_button("➕ Add Expense")

                if submit:

                    data = {
                        "crop_id": options[selected_crop],
                        "expense_date": str(expense_date),
                        "category": category,
                        "amount": amount,
                        "description": description
                    }

                    try:
                        api_post("/expenses", data)
                        st.success("Expense added successfully!")
                        st.rerun()

                    except requests.exceptions.RequestException as e:
                        show_api_error(e)

        st.divider()
        st.subheader("📋 Expense History")

        if st.button("Load Expenses"):

            expenses = api_get("/expenses")

            if expenses:
                st.dataframe(
                    expenses,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No expenses recorded yet.")

    except requests.exceptions.RequestException as e:
        show_api_error(e)


# ==========================================
# INVESTMENT CALCULATOR
# ==========================================

elif menu == "Investment":

    st.header("💰 Crop Investment Dashboard")
    st.caption("Review crop investment and expense totals.")

    try:
        crops = load_crops()

        if not crops:
            st.warning("Please register a crop first.")

        else:
            options = crop_dropdown(crops)

            selected_crop = st.selectbox(
                "Select Crop",
                list(options.keys())
            )

            if st.button("View Investment"):

                crop_id = options[selected_crop]

                result = api_get(
                    f"/crops/{crop_id}/investment"
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Total Investment",
                    f"₹{result['total_investment']:,.2f}"
                )

                col2.metric(
                    "Total Expenses",
                    result["total_expenses"]
                )

    except requests.exceptions.RequestException as e:
        show_api_error(e)


# ==========================================
# HARVEST AND PROFIT
# ==========================================

elif menu == "Harvest & Profit":

    st.header("🌾 Harvest & Profit Management")
    st.caption("Record harvest details and calculate profit or loss.")

    try:
        crops = load_crops()

        if not crops:
            st.warning("Please register a crop first.")

        else:
            options = crop_dropdown(crops)

            st.subheader("Add Harvest Details")

            with st.form("harvest_form"):

                selected_crop = st.selectbox(
                    "Select Crop",
                    list(options.keys())
                )

                harvest_date = st.date_input(
                    "Harvest Date",
                    value=date.today()
                )

                quantity_kg = st.number_input(
                    "Harvest Quantity (KG)",
                    min_value=0.1,
                    step=1.0
                )

                price_per_kg = st.number_input(
                    "Selling Price per KG (₹)",
                    min_value=0.1,
                    step=1.0
                )

                submit = st.form_submit_button("💾 Save Harvest")

                if submit:

                    data = {
                        "crop_id": options[selected_crop],
                        "harvest_date": str(harvest_date),
                        "quantity_kg": quantity_kg,
                        "price_per_kg": price_per_kg
                    }

                    try:
                        api_post("/harvest", data)
                        st.success("Harvest details saved!")

                    except requests.exceptions.RequestException as e:
                        show_api_error(e)

            st.divider()
            st.subheader("📊 Calculate Profit / Loss")

            selected_profit_crop = st.selectbox(
                "Choose Crop",
                list(options.keys()),
                key="profit_crop"
            )

            if st.button("Calculate Profit"):

                crop_id = options[selected_profit_crop]

                result = api_get(
                    f"/crops/{crop_id}/profit"
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Total Revenue",
                    f"₹{result.get('total_revenue', 0):,.2f}"
                )

                col2.metric(
                    "Total Investment",
                    f"₹{result.get('total_investment', 0):,.2f}"
                )

                col3.metric(
                    "Profit / Loss",
                    f"₹{result.get('profit_or_loss', 0):,.2f}"
                )

                st.write(
                    "Harvest Quantity:",
                    result.get("harvest_quantity_kg", 0),
                    "KG"
                )

    except requests.exceptions.RequestException as e:
        show_api_error(e)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    padding:20px;
    background:#17271f;
    border:1px solid #35543d;
    border-radius:14px;
">
    <h4 style="color:#b8f28b;">🌱 AgroPilot AI</h4>
    <p style="color:#a8c5ad;">
        Smart Farming Lifecycle Management System
    </p>
    <p style="color:#789982;font-size:12px;">
        From Seed to Harvest
    </p>
</div>
""", unsafe_allow_html=True)
