"""Quick check that every page loads and CRUD changes the database. Run: python test_smoke.py"""
import sqlite3
from app import app
from config import DB_PATH

c = app.test_client()
for url in ["/", "/requests", "/requests?q=air&status=Open", "/requests/new", "/requests/1", "/requests/1/edit"]:
    assert c.get(url).status_code == 200, url
con = sqlite3.connect(DB_PATH)
data = dict(asset_id=1, user_id=1, technician_id="", issue="TEST ROW", priority="High", status="Open",
            reported_at="2026-12-09T10:00", resolved_at="", cost="")
assert c.post("/requests/new", data=data).status_code == 302
rid = con.execute("SELECT request_id FROM maintenance_requests WHERE issue='TEST ROW'").fetchone()[0]
data.update(technician_id=3, status="Done", resolved_at="2026-12-09T15:00", cost="99")
c.post(f"/requests/{rid}/edit", data=data)
assert con.execute("SELECT status, cost, technician_id FROM maintenance_requests WHERE request_id=?", (rid,)).fetchone() == ("Done", 99.0, 3)
c.post(f"/requests/{rid}/delete")
assert con.execute("SELECT COUNT(*) FROM maintenance_requests WHERE request_id=?", (rid,)).fetchone()[0] == 0
bad = c.post("/requests/new", data=dict(data, cost="-5"), follow_redirects=True)
assert b"Could not save" in bad.data
print("All pages load, CRUD works, bad input is rejected.")
