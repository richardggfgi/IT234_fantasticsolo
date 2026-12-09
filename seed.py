"""Build the SQLite database from schema.sql and insert mock data (12 rows per table).
Run:  python seed.py   (deletes and recreates the database file)"""
import sqlite3
from config import BASE, DB_PATH, TABLES

buildings = [
    ("Engineering Building", "1 University Rd", 6), ("Science Building", "2 University Rd", 5),
    ("Library", "3 University Rd", 4), ("Administration Building", "4 University Rd", 3),
    ("IT Center", "5 University Rd", 7), ("Business School", "6 University Rd", 5),
    ("Arts Building", "7 University Rd", 4), ("Sports Complex", "8 University Rd", 2),
    ("Student Center", "9 University Rd", 3), ("Medical Building", "10 University Rd", 8),
    ("Dormitory A", "11 University Rd", 10), ("Cafeteria Hall", None, 2),
]

room_types = ["Classroom", "Office", "Lab", "Meeting"]
rooms = [(i + 1, f"{1 + i % 3}{i + 1:02d}", 1 + i % 3, room_types[i % 4]) for i in range(12)]

asset_kinds = [("Air conditioner", "Air Con", "AC"), ("Projector", "Projector", "PJ"),
               ("Ceiling light", "Lighting", "LT"), ("Desktop PC", "Computer", "PC")]
assets = []
for i in range(12):
    name, cat, code = asset_kinds[i % 4]
    room_id = i + 1
    status = "Broken" if i in (0, 4, 9) else ("Retired" if i == 11 else "Working")
    assets.append((room_id, f"{code}-R{room_id:02d}-01", name, cat, f"20{20 + i % 6}-0{1 + i % 9}-15", status))

users = [
    ("Napat Chaiyo", "napat@uni.example", "089-100-0001", "Computer Science"),
    ("Siriporn Kaewdee", "siriporn@uni.example", "089-100-0002", "Accounting"),
    ("Kittipong Rakdee", "kittipong@uni.example", None, "Engineering"),
    ("Pimchanok Sae-tang", "pimchanok@uni.example", "089-100-0004", "Library"),
    ("Arthit Wongsakul", "arthit@uni.example", "089-100-0005", None),
    ("Jiraporn Meesuk", "jiraporn@uni.example", "089-100-0006", "Business"),
    ("Tanawat Srisai", "tanawat@uni.example", None, "IT Support"),
    ("Chutima Inta", "chutima@uni.example", "089-100-0008", "Arts"),
    ("Pongsakorn Duangdee", "pongsakorn@uni.example", "089-100-0009", "Sports"),
    ("Wanida Thongkham", "wanida@uni.example", "089-100-0010", "Medicine"),
    ("Sakda Phonphan", "sakda@uni.example", "089-100-0011", "Administration"),
    ("Rattana Boonsri", "rattana@uni.example", "089-100-0012", "Student Affairs"),
]

technicians = [
    ("Somchai Jaidee", "Electrical", "081-000-0001", 1), ("Suda Wongsa", "HVAC", "081-000-0002", 1),
    ("Anan Sukjai", "Plumbing", "081-000-0003", 1), ("Malee Rattana", "IT", "081-000-0004", 1),
    ("Prasert Thongdee", "Electrical", "081-000-0005", 1), ("Nok Chantra", "HVAC", "081-000-0006", 0),
    ("Wichai Boonmee", "IT", "081-000-0007", 1), ("Kanya Srisuk", "IT", "081-000-0008", 1),
    ("Thana Phromma", "Plumbing", "081-000-0009", 1), ("Ploy Saengdao", "Electrical", "081-000-0010", 1),
    ("Chaiwat Kongkaew", "HVAC", "081-000-0011", 1), ("Orn Siriwan", "IT", "081-000-0012", 0),
]

# (asset_id, user_id, technician_id, issue, priority, status, reported_at, resolved_at, cost)
requests = [
    (1, 1, 2, "Air conditioner not cooling", "High", "In Progress", "2026-11-02 09:15", None, None),
    (2, 2, 5, "Projector will not turn on", "Medium", "Done", "2026-11-03 10:30", "2026-11-04 14:00", 850.0),
    (3, 3, 1, "Light flickering", "Low", "Done", "2026-11-05 08:45", "2026-11-05 16:20", 120.0),
    (4, 4, 4, "PC very slow and freezing", "Medium", "Done", "2026-11-07 13:10", "2026-11-08 11:00", 0.0),
    (5, 5, None, "Air conditioner leaking water", "Urgent", "Open", "2026-11-10 07:55", None, None),
    (6, 6, 7, "Projector image is blurry", "Low", "Cancelled", "2026-11-12 15:40", None, None),
    (7, 7, 10, "Two ceiling lights dead", "Medium", "In Progress", "2026-11-15 11:25", None, None),
    (8, 8, 8, "PC does not boot", "High", "Done", "2026-11-18 09:05", "2026-11-19 10:45", 2400.0),
    (9, 9, 11, "Air conditioner strange noise", "Medium", "Done", "2026-11-20 14:30", "2026-11-22 09:30", 1500.0),
    (10, 10, None, "Projector remote missing", "Low", "Open", "2026-11-25 10:00", None, None),
    (1, 11, 2, "Air conditioner not cooling again", "Urgent", "Open", "2026-12-01 08:20", None, None),
    (11, 12, 9, "Light switch sparks", "Urgent", "Done", "2026-12-03 16:10", "2026-12-03 18:00", 300.0),
]


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((BASE / "schema.sql").read_text(encoding="utf-8"))
    con.executemany("INSERT INTO buildings (name, address, floors) VALUES (?, ?, ?)", buildings)
    con.executemany("INSERT INTO rooms (building_id, room_number, floor, room_type) VALUES (?, ?, ?, ?)", rooms)
    con.executemany("INSERT INTO assets (room_id, asset_tag, name, category, purchase_date, status) "
                    "VALUES (?, ?, ?, ?, ?, ?)", assets)
    con.executemany("INSERT INTO users (full_name, email, phone, department) VALUES (?, ?, ?, ?)", users)
    con.executemany("INSERT INTO technicians (full_name, specialty, phone, is_active) VALUES (?, ?, ?, ?)", technicians)
    con.executemany("INSERT INTO maintenance_requests (asset_id, user_id, technician_id, issue, priority, status, "
                    "reported_at, resolved_at, cost) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", requests)
    con.commit()
    for t in TABLES:
        print(f"{t}: {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]} rows")
    con.close()


if __name__ == "__main__":
    main()
