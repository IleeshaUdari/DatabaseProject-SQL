import os
import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiet_attic_films.db")

app = FastAPI(title="Quiet Attic Films Production API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS clients (
            client_id TEXT PRIMARY KEY,
            client_name TEXT NOT NULL,
            contact_number TEXT NOT NULL,
            email TEXT NOT NULL,
            city TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS productions (
            production_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            production_type TEXT NOT NULL,
            budget REAL NOT NULL,
            client_id TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'In Production'
        );
        CREATE TABLE IF NOT EXISTS locations (
            location_id TEXT PRIMARY KEY,
            location_name TEXT NOT NULL,
            address TEXT NOT NULL,
            daily_rate REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS staff (
            staff_id TEXT PRIMARY KEY,
            staff_name TEXT NOT NULL,
            role TEXT NOT NULL,
            daily_rate REAL NOT NULL,
            phone TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS properties (
            property_id TEXT PRIMARY KEY,
            property_name TEXT NOT NULL,
            category TEXT NOT NULL,
            rental_cost REAL NOT NULL
        );
        """
    )

    if cur.execute("SELECT COUNT(*) FROM clients").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO clients VALUES (?, ?, ?, ?, ?)",
            [
                ("CL-001", "Lanka Media Corp", "0112345678", "media@lankacorp.lk", "Colombo"),
                ("CL-002", "Ceylon Tea Exports", "0812223344", "brand@ceylontea.lk", "Kandy"),
                ("CL-003", "Horizon Tourism", "0912233445", "ads@horizontourism.lk", "Galle"),
            ],
        )
    if cur.execute("SELECT COUNT(*) FROM productions").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO productions VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("PR-001", "Ceylon Sunrise Commercial", "TV Commercial", 1500000.0, "CL-002", "In Production"),
                ("PR-002", "Island Heritage Documentary", "Documentary", 2800000.0, "CL-003", "Post-Production"),
                ("PR-003", "Urban Pulse Promo", "Music Video", 950000.0, "CL-001", "Completed"),
            ],
        )
    if cur.execute("SELECT COUNT(*) FROM locations").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO locations VALUES (?, ?, ?, ?)",
            [
                ("LOC-01", "Galle Fort Ramparts", "Galle Fort, Southern Province", 45000.0),
                ("LOC-02", "Peradeniya Tea Estate", "Peradeniya, Kandy", 35000.0),
                ("LOC-03", "Lotus Studio Stage A", "Nawala, Colombo", 60000.0),
            ],
        )
    if cur.execute("SELECT COUNT(*) FROM staff").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO staff VALUES (?, ?, ?, ?, ?)",
            [
                ("STF-01", "Kasun Perera", "Director", 25000.0, "0771112233"),
                ("STF-02", "Nimali Silva", "Cinematographer", 22000.0, "0774445566"),
                ("STF-03", "Ruwan Fernando", "Sound Engineer", 15000.0, "0717778899"),
            ],
        )
    if cur.execute("SELECT COUNT(*) FROM properties").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO properties VALUES (?, ?, ?, ?)",
            [
                ("PRP-01", "RED Komodo 6K Camera", "Camera Gear", 35000.0),
                ("PRP-02", "Vintage Colonial Car", "Vehicle Prop", 28000.0),
                ("PRP-03", "ARRI SkyPanel Lighting Kit", "Lighting", 18000.0),
            ],
        )
    conn.commit()
    conn.close()


init_db()


class ClientIn(BaseModel):
    client_id: str = Field(..., min_length=1)
    client_name: str = Field(..., min_length=1)
    contact_number: str
    email: str
    city: str


class ProductionIn(BaseModel):
    production_id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    production_type: str
    budget: float = Field(..., ge=0)
    client_id: str
    status: str = "In Production"


class LocationIn(BaseModel):
    location_id: str = Field(..., min_length=1)
    location_name: str
    address: str
    daily_rate: float = Field(..., ge=0)


class StaffIn(BaseModel):
    staff_id: str = Field(..., min_length=1)
    staff_name: str
    role: str
    daily_rate: float = Field(..., ge=0)
    phone: str


class PropertyIn(BaseModel):
    property_id: str = Field(..., min_length=1)
    property_name: str
    category: str
    rental_cost: float = Field(..., ge=0)


@app.get("/health")
def health():
    return {"status": "ok", "service": "Quiet Attic Films API"}


@app.get("/clients")
def get_clients():
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM clients ORDER BY client_id").fetchall()]
    conn.close()
    return rows


@app.post("/clients", status_code=201)
def create_client(payload: ClientIn):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO clients VALUES (?, ?, ?, ?, ?)",
            (payload.client_id, payload.client_name, payload.contact_number, payload.email, payload.city),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=409, detail="Client ID already exists")
    conn.close()
    return payload.model_dump()


@app.get("/productions")
def get_productions():
    conn = get_conn()
    rows = [
        dict(r)
        for r in conn.execute(
            """
            SELECT p.*, c.client_name
            FROM productions p
            LEFT JOIN clients c ON p.client_id = c.client_id
            ORDER BY p.production_id
            """
        ).fetchall()
    ]
    conn.close()
    return rows


@app.post("/productions", status_code=201)
def create_production(payload: ProductionIn):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO productions VALUES (?, ?, ?, ?, ?, ?)",
            (payload.production_id, payload.title, payload.production_type, payload.budget, payload.client_id, payload.status),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=409, detail="Production ID already exists")
    conn.close()
    return payload.model_dump()


@app.get("/locations")
def get_locations():
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM locations ORDER BY location_id").fetchall()]
    conn.close()
    return rows


@app.post("/locations", status_code=201)
def create_location(payload: LocationIn):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO locations VALUES (?, ?, ?, ?)",
            (payload.location_id, payload.location_name, payload.address, payload.daily_rate),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=409, detail="Location ID already exists")
    conn.close()
    return payload.model_dump()


@app.get("/staff")
def get_staff():
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM staff ORDER BY staff_id").fetchall()]
    conn.close()
    return rows


@app.post("/staff", status_code=201)
def create_staff(payload: StaffIn):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO staff VALUES (?, ?, ?, ?, ?)",
            (payload.staff_id, payload.staff_name, payload.role, payload.daily_rate, payload.phone),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=409, detail="Staff ID already exists")
    conn.close()
    return payload.model_dump()


@app.get("/properties")
def get_properties():
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM properties ORDER BY property_id").fetchall()]
    conn.close()
    return rows


@app.post("/properties", status_code=201)
def create_property(payload: PropertyIn):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO properties VALUES (?, ?, ?, ?)",
            (payload.property_id, payload.property_name, payload.category, payload.rental_cost),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=409, detail="Property ID already exists")
    conn.close()
    return payload.model_dump()
