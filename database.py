import os
import sqlite3
from datetime import datetime

# Embarko DATA_DIR use karega; local machine par current folder use hoga
DATA_DIR = os.environ.get("DATA_DIR", ".")
os.makedirs(DATA_DIR, exist_ok=True)
DB_NAME = os.path.join(DATA_DIR, "medirail.db")

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Table 1: Passenger emergency requests
    cur.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            train_no TEXT,
            coach TEXT,
            seat TEXT,
            passenger_name TEXT,
            issue TEXT,
            priority TEXT,
            medical_notes TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)

    # Table 2: Train Medical Compartment stock
    cur.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT UNIQUE,
            category TEXT,
            quantity INTEGER,
            min_threshold INTEGER
        )
    """)

    # Add sample inventory if empty
    cur.execute("SELECT COUNT(*) FROM inventory")
    if cur.fetchone()[0] == 0:
        sample_stock = [
            ("Paracetamol 500mg", "Medicine", 40, 10),
            ("ORS Packets", "Hydration", 25, 10),
            ("First-Aid Bandages", "Trauma", 15, 5),
            ("Aspirin (Emergency)", "Cardiac", 8, 10),
            ("Oxygen Cylinder (Portable)", "Critical", 2, 2),
            ("BP & Sugar Monitor", "Equipment", 2, 1),
            ("Asthma Inhaler", "Respiratory", 4, 3),
        ]
        cur.executemany(
            "INSERT INTO inventory (item_name, category, quantity, min_threshold) VALUES (?, ?, ?, ?)",
            sample_stock,
        )

    # Add 2 sample requests if empty (so dashboard looks alive in demo)
    cur.execute("SELECT COUNT(*) FROM requests")
    if cur.fetchone()[0] == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        sample_reqs = [
            ("12915", "B2", "45", "Ramesh Verma", "BP / Dizziness", "Urgent", "Takes BP tablet daily", "Pending", now),
            ("12915", "S4", "18", "Ananya Joshi", "Fever / Headache", "Normal", "No known allergies", "Pending", now),
        ]
        cur.executemany(
            """INSERT INTO requests
            (train_no, coach, seat, passenger_name, issue, priority, medical_notes, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            sample_reqs,
        )

    conn.commit()
    conn.close()


def add_request(train_no, coach, seat, passenger_name, issue, priority, medical_notes):
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cur.execute(
        """INSERT INTO requests
        (train_no, coach, seat, passenger_name, issue, priority, medical_notes, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending', ?)""",
        (train_no, coach, seat, passenger_name, issue, priority, medical_notes, now),
    )
    conn.commit()
    conn.close()


def update_request_status(req_id, new_status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE requests SET status = ? WHERE id = ?", (new_status, req_id))
    conn.commit()
    conn.close()


def update_stock(item_id, new_qty):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE inventory SET quantity = ? WHERE id = ?", (max(0, new_qty), item_id))
    conn.commit()
    conn.close()