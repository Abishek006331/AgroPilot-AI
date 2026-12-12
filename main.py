
import os
import uuid
import shutil

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form
)
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from models import (
    create_farmer_table,
    update_farmer_table,
    create_crop_table,
    create_growth_table,
    create_photo_table,
    create_expense_table,
    create_harvest_table
)

from database import get_connection


# App configuration
app = FastAPI(title="AgroPilot AI")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads"
)


# Database startup
@app.on_event("startup")
def startup():
    create_farmer_table()
    update_farmer_table()
    create_crop_table()
    create_growth_table()
    create_photo_table()
    create_expense_table()
    create_harvest_table()


# Data models
class Farmer(BaseModel):
    name: str
    phone: str
    village: str
    language: str = "English"


class Crop(BaseModel):
    farmer_id: int
    crop_name: str
    planting_date: str
    land_area: float
    land_unit: str = "Acres"


class GrowthRecord(BaseModel):
    crop_id: int
    record_date: str
    height_cm: float
    health_status: str
    notes: str


class Expense(BaseModel):
    crop_id: int
    expense_date: str
    category: str
    amount: float
    description: str = ""


class Harvest(BaseModel):
    crop_id: int
    harvest_date: str
    quantity_kg: float
    price_per_kg: float


# Home API
@app.get("/")
def home():
    return {
        "message": "Welcome to AgroPilot AI"
    }


# Register farmer
@app.post("/farmers")
def register_farmer(farmer: Farmer):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO farmers (name, phone, village, language)
            VALUES (?, ?, ?, ?)
            """,
            (
                farmer.name,
                farmer.phone,
                farmer.village,
                farmer.language
            )
        )

        connection.commit()

        return {
            "message": "Farmer registered successfully"
        }

    finally:
        connection.close()


# Get farmers
@app.get("/farmers")
def get_farmers():
    connection = get_connection()

    try:
        farmers = connection.execute(
            "SELECT * FROM farmers"
        ).fetchall()

        return [dict(farmer) for farmer in farmers]

    finally:
        connection.close()


# Register crop
@app.post("/crops")
def register_crop(crop: Crop):
    connection = get_connection()

    try:
        farmer = connection.execute(
            "SELECT id FROM farmers WHERE id = ?",
            (crop.farmer_id,)
        ).fetchone()

        if farmer is None:
            raise HTTPException(
                status_code=404,
                detail="Farmer not found"
            )

        connection.execute(
            """
            INSERT INTO crops
            (farmer_id, crop_name, planting_date, land_area, land_unit)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                crop.farmer_id,
                crop.crop_name,
                crop.planting_date,
                crop.land_area,
                crop.land_unit
            )
        )

        connection.commit()

        return {
            "message": "Crop registered successfully"
        }

    finally:
        connection.close()


# Get crops
@app.get("/crops")
def get_crops():
    connection = get_connection()

    try:
        crops = connection.execute(
            "SELECT * FROM crops"
        ).fetchall()

        return [dict(crop) for crop in crops]

    finally:
        connection.close()


# Add growth record
@app.post("/growth")
def add_growth_record(record: GrowthRecord):
    connection = get_connection()

    try:
        crop = connection.execute(
            "SELECT id FROM crops WHERE id = ?",
            (record.crop_id,)
        ).fetchone()

        if crop is None:
            raise HTTPException(
                status_code=404,
                detail="Crop not found"
            )

        connection.execute(
            """
            INSERT INTO growth_records
            (crop_id, record_date, height_cm, health_status, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                record.crop_id,
                record.record_date,
                record.height_cm,
                record.health_status,
                record.notes
            )
        )

        connection.commit()

        return {
            "message": "Growth record added successfully"
        }

    finally:
        connection.close()


# Get growth records
@app.get("/growth")
def get_growth_records():
    connection = get_connection()

    try:
        records = connection.execute(
            "SELECT * FROM growth_records"
        ).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()


# Upload crop photo
@app.post("/crops/{crop_id}/photos")
def upload_crop_photo(
    crop_id: int,
    record_date: str = Form(...),
    photo: UploadFile = File(...)
):
    connection = get_connection()

    try:
        crop = connection.execute(
            "SELECT id FROM crops WHERE id = ?",
            (crop_id,)
        ).fetchone()

        if crop is None:
            raise HTTPException(
                status_code=404,
                detail="Crop not found"
            )

        if photo.content_type not in ["image/jpeg", "image/png"]:
            raise HTTPException(
                status_code=400,
                detail="Only JPG and PNG allowed"
            )

        extension = (
            ".jpg"
            if photo.content_type == "image/jpeg"
            else ".png"
        )

        filename = f"crop_{crop_id}_{uuid.uuid4().hex}{extension}"
        file_path = os.path.join(UPLOAD_DIR, filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(photo.file, buffer)

        connection.execute(
            """
            INSERT INTO crop_photos
            (crop_id, record_date, filename, file_path)
            VALUES (?, ?, ?, ?)
            """,
            (crop_id, record_date, filename, file_path)
        )

        connection.commit()

        return {
            "message": "Photo saved successfully",
            "filename": filename
        }

    finally:
        photo.file.close()
        connection.close()


# Get crop photos
@app.get("/crops/{crop_id}/photos")
def get_crop_photos(crop_id: int):
    connection = get_connection()

    try:
        photos = connection.execute(
            """
            SELECT * FROM crop_photos
            WHERE crop_id = ?
            ORDER BY record_date
            """,
            (crop_id,)
        ).fetchall()

        return [dict(photo) for photo in photos]

    finally:
        connection.close()


# Add expense
@app.post("/expenses")
def add_expense(expense: Expense):
    connection = get_connection()

    try:
        crop = connection.execute(
            "SELECT id FROM crops WHERE id = ?",
            (expense.crop_id,)
        ).fetchone()

        if crop is None:
            raise HTTPException(
                status_code=404,
                detail="Crop not found"
            )

        connection.execute(
            """
            INSERT INTO expenses
            (crop_id, expense_date, category, amount, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                expense.crop_id,
                expense.expense_date,
                expense.category,
                expense.amount,
                expense.description
            )
        )

        connection.commit()

        return {
            "message": "Expense added successfully"
        }

    finally:
        connection.close()


# Get expenses
@app.get("/expenses")
def get_expenses():
    connection = get_connection()

    try:
        expenses = connection.execute(
            "SELECT * FROM expenses ORDER BY expense_date"
        ).fetchall()

        return [dict(expense) for expense in expenses]

    finally:
        connection.close()


# Calculate investment
@app.get("/crops/{crop_id}/investment")
def get_total_investment(crop_id: int):
    connection = get_connection()

    try:
        crop = connection.execute(
            "SELECT id FROM crops WHERE id = ?",
            (crop_id,)
        ).fetchone()

        if crop is None:
            raise HTTPException(
                status_code=404,
                detail="Crop not found"
            )

        result = connection.execute(
            """
            SELECT
                COALESCE(SUM(amount), 0) AS total_investment,
                COUNT(*) AS total_expenses
            FROM expenses
            WHERE crop_id = ?
            """,
            (crop_id,)
        ).fetchone()

        return {
            "crop_id": crop_id,
            "total_expenses": result["total_expenses"],
            "total_investment": result["total_investment"]
        }

    finally:
        connection.close()


# Add harvest
@app.post("/harvest")
def add_harvest(harvest: Harvest):
    connection = get_connection()

    try:
        crop = connection.execute(
            "SELECT id FROM crops WHERE id = ?",
            (harvest.crop_id,)
        ).fetchone()

        if crop is None:
            raise HTTPException(
                status_code=404,
                detail="Crop not found"
            )

        connection.execute(
            """
            INSERT INTO harvests
            (crop_id, harvest_date, quantity_kg, price_per_kg)
            VALUES (?, ?, ?, ?)
            """,
            (
                harvest.crop_id,
                harvest.harvest_date,
                harvest.quantity_kg,
                harvest.price_per_kg
            )
        )

        connection.commit()

        return {
            "message": "Harvest details added successfully"
        }

    finally:
        connection.close()


# Calculate profit or loss
@app.get("/crops/{crop_id}/profit")
def calculate_profit(crop_id: int):
    connection = get_connection()

    try:
        crop = connection.execute(
            "SELECT id FROM crops WHERE id = ?",
            (crop_id,)
        ).fetchone()

        if crop is None:
            raise HTTPException(
                status_code=404,
                detail="Crop not found"
            )

        harvest = connection.execute(
            """
            SELECT
                COALESCE(SUM(quantity_kg * price_per_kg), 0) AS revenue,
                COALESCE(SUM(quantity_kg), 0) AS quantity
            FROM harvests
            WHERE crop_id = ?
            """,
            (crop_id,)
        ).fetchone()

        expenses = connection.execute(
            """
            SELECT COALESCE(SUM(amount), 0) AS investment
            FROM expenses
            WHERE crop_id = ?
            """,
            (crop_id,)
        ).fetchone()

        revenue = harvest["revenue"]
        investment = expenses["investment"]

        return {
            "crop_id": crop_id,
            "harvest_quantity_kg": harvest["quantity"],
            "total_revenue": revenue,
            "total_investment": investment,
            "profit_or_loss": revenue - investment
        }

    finally:
        connection.close()
