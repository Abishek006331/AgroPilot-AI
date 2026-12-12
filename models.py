from backend.database import get_connection


def create_farmer_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS farmers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            village TEXT
        )
    """)

    connection.commit()
    connection.close()


def update_farmer_table():
    connection = get_connection()

    columns = connection.execute(
        "PRAGMA table_info(farmers)"
    ).fetchall()

    column_names = [column["name"] for column in columns]

    if "language" not in column_names:
        connection.execute("""
            ALTER TABLE farmers
            ADD COLUMN language TEXT DEFAULT 'English'
        """)

    connection.commit()
    connection.close()
def create_crop_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS crops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER NOT NULL,
            crop_name TEXT NOT NULL,
            planting_date TEXT NOT NULL,
            land_area REAL NOT NULL,
            land_unit TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()
def create_growth_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS growth_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_id INTEGER NOT NULL,
            record_date TEXT NOT NULL,
            height_cm REAL,
            health_status TEXT,
            notes TEXT
        )
    """)

    connection.commit()
    connection.close()
def create_photo_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS crop_photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_id INTEGER NOT NULL,
            record_date TEXT NOT NULL,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()
def create_expense_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_id INTEGER NOT NULL,
            expense_date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT
        )
    """)

    connection.commit()
    connection.close()    
def create_harvest_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS harvests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_id INTEGER NOT NULL,
            harvest_date TEXT NOT NULL,
            quantity_kg REAL NOT NULL,
            price_per_kg REAL NOT NULL
        )
    """)

    connection.commit()
    connection.close()   