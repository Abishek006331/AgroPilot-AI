
import streamlit as st
import requests
from ai_agent import crop_recommendation


st.set_page_config(
    page_title="AgroPilot AI",
    page_icon="🌱",
    layout="wide"
)

API_URL = "https://agropilot-ai.onrender.com"
TIMEOUT = 10


# -------------------------------
# API HELPER
# -------------------------------

def api_get(endpoint):
    return requests.get(
        f"{API_URL}{endpoint}",
        timeout=TIMEOUT
    )


def api_post(endpoint, data=None, files=None):
    return requests.post(
        f"{API_URL}{endpoint}",
        json=data,
        data=data if files else None,
        files=files,
        timeout=TIMEOUT
    )


def show_error(error):
    st.error(f"Backend connection error: {error}")


# -------------------------------
# HEADER
# -------------------------------

st.title("🌱 AgroPilot AI")

st.subheader("Smart Farming Lifecycle Management System")
st.write(
    "From Seed to Harvest – Every Day, "
    "Every Expense, Every Decision."
)

st.divider()


# -------------------------------
# SIDEBAR MENU
# -------------------------------

menu = st.sidebar.selectbox(
    "Select Menu",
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


# -------------------------------
# DASHBOARD
# -------------------------------

if menu == "Dashboard":

    st.header("📊 Farm Dashboard")

    try:
        farmers = api_get("/farmers").json()
        crops = api_get("/crops").json()
        expenses = api_get("/expenses").json()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Farmers", len(farmers))
        col2.metric("Total Crops", len(crops))
        col3.metric("Total Expenses", len(expenses))

    except requests.exceptions.RequestException as e:
        show_error(e)


# -------------------------------
# FARMER MANAGEMENT
# -------------------------------

elif menu == "Farmers":

    st.header("👨‍🌾 Farmer Management")

    st.subheader("Register New Farmer")

    with st.form("farmer_form"):

        name = st.text_input("Farmer Name")
        phone = st.text_input("Phone Number")
        village = st.text_input("Village")

        language = st.selectbox(
            "Language",
            ["Tamil", "English"]
        )

        submit = st.form_submit_button("Register Farmer")

        if submit:

            if not name or not phone or not village:
                st.warning("Please fill all fields.")

            else:
                data = {
                    "name": name,
                    "phone": phone,
                    "village": village,
                    "language": language
                }

                try:
                    response = api_post("/farmers", data)

                    if response.status_code in [200, 201]:
                        st.success("Farmer registered successfully!")
                    else:
                        st.error(response.text)

                except requests.exceptions.RequestException as e:
                    show_error(e)

    st.divider()
    st.subheader("Registered Farmers")

    if st.button("Load Farmers"):

        try:
            response = api_get("/farmers")

            if response.status_code == 200:
                st.dataframe(response.json())
            else:
                st.error(response.text)

        except requests.exceptions.RequestException as e:
            show_error(e)


# -------------------------------
# CROP MANAGEMENT
# -------------------------------

elif menu == "Crops":

    st.header("🌾 Crop Management")

    try:
        farmers = api_get("/farmers").json()

        if farmers:

            farmer_options = {
                f"{f['name']} (ID: {f['id']})": f["id"]
                for f in farmers
            }

            with st.form("crop_form"):

                farmer_name = st.selectbox(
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
                        "Sugarcane"
                    ]
                )

                variety = st.text_input("Crop Variety")
                planting_date = st.date_input("Planting Date")

                land_area = st.number_input(
                    "Land Area (Acres)",
                    min_value=0.1,
                    step=0.1
                )

                submit = st.form_submit_button("Register Crop")

                if submit:

                    data = {
                        "farmer_id": farmer_options[farmer_name],
                        "crop_name": crop_name,
                        "variety": variety,
                        "planting_date": str(planting_date),
                        "land_area": land_area
                    }

                    response = api_post("/crops", data)

                    if response.status_code in [200, 201]:
                        st.success("Crop registered successfully!")
                    else:
                        st.error(response.text)

        else:
            st.warning("First register a farmer.")

        st.divider()
        st.subheader("Registered Crops")

        if st.button("Load Crops"):

            response = api_get("/crops")

            if response.status_code == 200:
                st.dataframe(response.json())
            else:
                st.error(response.text)

    except requests.exceptions.RequestException as e:
        show_error(e)


# -------------------------------
# GROWTH TRACKING
# -------------------------------

elif menu == "Growth Tracking":

    st.header("🌿 Crop Growth Tracking")

    try:
        crops = api_get("/crops").json()

        if crops:

            crop_options = {
                f"{c['crop_name']} (ID: {c['id']})": c["id"]
                for c in crops
            }

            with st.form("growth_form"):

                selected_crop = st.selectbox(
                    "Select Crop",
                    list(crop_options.keys())
                )

                record_date = st.date_input("Record Date")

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
                        "crop_id": crop_options[selected_crop],
                        "record_date": str(record_date),
                        "height_cm": height_cm,
                        "health_status": health_status,
                        "notes": notes
                    }

                    response = api_post("/growth", data)

                    if response.status_code in [200, 201]:
                        st.success("Growth record saved successfully!")
                    else:
                        st.error(response.text)

        else:
            st.warning("Please register a crop first.")

        st.divider()
        st.subheader("Growth History")

        if st.button("Load Growth Records"):

            response = api_get("/growth")

            if response.status_code == 200:
                st.dataframe(response.json())
            else:
                st.error(response.text)

    except requests.exceptions.RequestException as e:
        show_error(e)


# -------------------------------
# CROP PHOTO UPLOAD
# -------------------------------

elif menu == "Crop Photo Upload":

    st.header("📸 Crop Photo Upload")

    try:
        crops = api_get("/crops").json()

        if crops:

            crop_options = {
                f"{c['crop_name']} (ID: {c['id']})": c["id"]
                for c in crops
            }

            selected_crop = st.selectbox(
                "Select Crop",
                list(crop_options.keys())
            )

            record_date = st.date_input("Photo Date")

            uploaded_file = st.file_uploader(
                "Upload Crop Photo",
                type=["jpg", "jpeg", "png"]
            )

            if uploaded_file is not None:

                st.image(
                    uploaded_file,
                    caption="Selected Crop Photo",
                    width=300
                )

            if st.button("Upload Photo"):

                if uploaded_file is None:
                    st.warning("Please select a photo.")

                else:

                    crop_id = crop_options[selected_crop]

                    files = {
                       "photo": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type
                       )
                    }
                    form_data = {
                        "record_date": str(record_date)
                    }

                    response = requests.post(
                        f"{API_URL}/crops/{crop_id}/photos",
                        data=form_data,
                        files=files,
                        timeout=TIMEOUT
                    )

                    if response.status_code in [200, 201]:
                        st.success("Crop photo uploaded successfully!")
                    else:
                        st.error(response.text)
                    st.divider()
        st.subheader("📸 Crop Photo History")

        if st.button("View Photo History"):

            crop_id = crop_options[selected_crop]

            response = requests.get(
                f"{API_URL}/crops/{crop_id}/photos",
                timeout=10
            )

            if response.status_code == 200:

                photos = response.json()

                if photos:
                    for photo in photos:
                        st.write("Photo Date:", photo["record_date"])
                        st.write("File Name:", photo["filename"])

                        image_url = f"{API_URL}/uploads/{photo['filename']}"

                        st.image(image_url, width=300)

                        st.divider()
                else:
                    st.info("No crop photos uploaded yet.")

            else:
                st.error(response.text)            

        else:
            st.warning("Please register a crop first.")

    except requests.exceptions.RequestException as e:
        show_error(e)


# -------------------------------
# AI RECOMMENDATION
# -------------------------------

elif menu == "AI Recommendation":

    st.header("🤖 AgroPilot AI Recommendation")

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

    if st.button("Get AI Recommendations"):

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

        except Exception as e:
            st.error(f"AI Recommendation Error: {e}")


# -------------------------------
# EXPENSE MANAGEMENT
# -------------------------------

elif menu == "Expenses":

    st.header("💰 Daily Farm Expenses")

    try:
        crops = api_get("/crops").json()

        if crops:

            crop_options = {
                f"{c['crop_name']} (ID: {c['id']})": c["id"]
                for c in crops
            }

            with st.form("expense_form"):

                selected_crop = st.selectbox(
                    "Select Crop",
                    list(crop_options.keys())
                )

                expense_date = st.date_input("Expense Date")

                category = st.selectbox(
                    "Expense Category",
                    [
                        "Seeds",
                        "Fertilizer",
                        "Labour",
                        "Irrigation",
                        "Transport",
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
                        "crop_id": crop_options[selected_crop],
                        "expense_date": str(expense_date),
                        "category": category,
                        "amount": amount,
                        "description": description
                    }

                    response = api_post("/expenses", data)

                    if response.status_code in [200, 201]:
                        st.success("Expense added successfully!")
                    else:
                        st.error(response.text)

        else:
            st.warning("Please register a crop first.")

        st.divider()
        st.subheader("Expense History")

        if st.button("Load Expenses"):

            response = api_get("/expenses")

            if response.status_code == 200:
                st.dataframe(response.json())
            else:
                st.error(response.text)

    except requests.exceptions.RequestException as e:
        show_error(e)


# -------------------------------
# INVESTMENT CALCULATOR
# -------------------------------

elif menu == "Investment":

    st.header("💰 Crop Investment Dashboard")

    try:
        crops = api_get("/crops").json()

        if crops:

            crop_options = {
                f"{c['crop_name']} (ID: {c['id']})": c["id"]
                for c in crops
            }

            selected_crop = st.selectbox(
                "Select Crop",
                list(crop_options.keys())
            )

            if st.button("View Investment"):

                crop_id = crop_options[selected_crop]

                result = api_get(
                    f"/crops/{crop_id}/investment"
                )

                if result.status_code == 200:

                    data = result.json()

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Total Investment",
                        f"₹{data['total_investment']}"
                    )

                    col2.metric(
                        "Total Expenses",
                        data["total_expenses"]
                    )

                else:
                    st.error(result.text)

        else:
            st.warning("Please register a crop first.")

    except requests.exceptions.RequestException as e:
        show_error(e)


# -------------------------------
# HARVEST AND PROFIT
# -------------------------------

elif menu == "Harvest & Profit":

    st.header("🌾 Harvest & Profit Management")

    try:
        crops = api_get("/crops").json()

        if crops:

            crop_options = {
                f"{c['crop_name']} (ID: {c['id']})": c["id"]
                for c in crops
            }

            st.subheader("Add Harvest Details")

            with st.form("harvest_form"):

                selected_crop = st.selectbox(
                    "Select Crop",
                    list(crop_options.keys())
                )

                harvest_date = st.date_input("Harvest Date")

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
                        "crop_id": crop_options[selected_crop],
                        "harvest_date": str(harvest_date),
                        "quantity_kg": quantity_kg,
                        "price_per_kg": price_per_kg
                    }

                    response = api_post("/harvest", data)

                    if response.status_code in [200, 201]:
                        st.success("Harvest details saved successfully!")
                    else:
                        st.error(response.text)

            st.divider()
            st.subheader("Calculate Profit / Loss")

            selected_profit_crop = st.selectbox(
                "Choose Crop",
                list(crop_options.keys()),
                key="profit_crop"
            )

            if st.button("Calculate Profit"):

                crop_id = crop_options[selected_profit_crop]

                response = api_get(
                    f"/crops/{crop_id}/profit"
                )

                if response.status_code == 200:

                    result = response.json()

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Total Revenue",
                        f"₹{result.get('total_revenue', 0)}"
                    )

                    col2.metric(
                        "Total Investment",
                        f"₹{result.get('total_investment', 0)}"
                    )

                    col3.metric(
                        "Profit / Loss",
                        f"₹{result.get('profit_or_loss', 0)}"
                    )

                    st.write(
                        "Harvest Quantity:",
                        result.get("harvest_quantity_kg", 0),
                        "KG"
                    )

                else:
                    st.error(response.text)

        else:
            st.warning("Please register a crop first.")

    except requests.exceptions.RequestException as e:
        show_error(e)
