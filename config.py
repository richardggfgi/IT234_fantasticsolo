"""Settings shared by app.py and seed.py. Change values here in one place.
(If you edit STATUSES or PRIORITIES, update the CHECK lists in schema.sql too, then re-run seed.py.)"""
from pathlib import Path

BASE = Path(__file__).parent
DB_NAME = "Smart_Office.db"          # the sheet also mentions database.db
DB_PATH = BASE / DB_NAME

STATUSES = ["Open", "In Progress", "Done", "Cancelled"]
PRIORITIES = ["Low", "Medium", "High", "Urgent"]
TABLES = ["buildings", "rooms", "assets", "users", "technicians", "maintenance_requests"]
