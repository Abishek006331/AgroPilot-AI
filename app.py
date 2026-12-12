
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
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #f5f9f4;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    [data-testid="stSidebar"] {
        background-color: #e8f3e8;
    }

    h1, h2, h3 {
        color: #176b38;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        width: 100%;
        min-height: 45px;
        border-radius: 10px;
        border: none;
        background-color: #218c4b;
        color: white;
        font-weight: 600;
    }

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background-color: #176b38;
        color: white;
        border: none;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #dcebdc;
    }

    [data-testid="stForm"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #dcebdc;
    }

    .hero {
        background: linear-gradient(120deg, #176b38, #55a96c);
        color: white;
        padding: 25px;
        border-radius: 16px;
        margin-bottom: 20px;
    }

    .hero h1 {
        color: white;
    }

    .small-note {
        color: #56715c;
        font-size: 14px;
    }

    @media (max-width: 640px) {
        .block-container {
            padding: 1rem 0.8rem 2rem 0.8rem;
        }

        .hero {
            padding: 18px;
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
    <p>Smart Farming Lifecycle Management System</p>
    <p>From Seed to Harvest – Every Day, Every Expense, Every Decision.</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🌱 AgroPilot AI")
st.sidebar.caption("Smart Farming Platform")

language = st.sidebar.selectbox(
    "Choose Language",
    ["English", "Tamil"]
)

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
    ]
)

st.sidebar.divider()
st.sidebar.caption("AgroPilot AI | Smart Farming")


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
    st.write("Your farming activities at a glance.")

    try:
        farmers = load_farmers()
        crops = load_crops()
        expenses = api_get("/expenses")

        col1, col2, col3 = st.columns(3)

        col1.metric("👨‍🌾 Total Farmers", len(farmers))
        col2.metric("🌾 Total Crops", len(crops))
        col3.metric("💰 Expense Entries", len(expenses))

        st.divider()
        st.subheader("Recent Registered Crops")

        if crops:
            st.dataframe(
                crops,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No crops registered yet.")

        st.subheader("Recent Expenses")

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

    with st.form("farmer_form"):

        name = st.text_input("Farmer Name")
        phone = st.text_input("Phone Number")
        village = st.text_input("Village")

        farmer_language = st.selectbox(
            "Preferred Language",
            ["Tamil", "English"]
        )

        submit = st.form_submit_button("Register Farmer")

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
    st.subheader("Registered Farmers")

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

                submit = st.form_submit_button("Register Crop")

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
        st.subheader("Registered Crops")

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

                submit = st.form_submit_button("Save Growth Record")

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
        st.subheader("Growth History")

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

            if st.button("Upload Photo"):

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

        if st.button("Get Recommendations"):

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

                submit = st.form_submit_button("Add Expense")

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
        st.subheader("Expense History")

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

                submit = st.form_submit_button("Save Harvest")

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
            st.subheader("Calculate Profit / Loss")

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

st.markdown(
    "<p style='text-align:center;color:#56715c;'>"
    "🌱 AgroPilot AI | Smart Farming Lifecycle Management"
    "</p>",
    unsafe_allow_html=True
)
