"""IT234 Mini Project: Smart Building Maintenance (Flask + SQLite).
Run:  pip install -r requirements.txt
      python seed.py   (creates the database with mock data)
      python app.py    (open http://127.0.0.1:5000)"""
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, g
from config import DB_PATH, STATUSES, PRIORITIES, TABLES

app = Flask(__name__)
app.secret_key = "it234-mini-project"   # needed for flash messages


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")   # SQLite enforces FKs only when this is on
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ---------- Dashboard: JOIN across all 6 tables ----------
DASHBOARD_SQL = """
SELECT r.request_id, r.issue, r.priority, r.status, r.reported_at, r.cost,
       a.asset_tag, a.name AS asset_name,
       rm.room_number, b.name AS building,
       u.full_name AS reporter,
       COALESCE(t.full_name, '- not assigned -') AS technician
FROM maintenance_requests r
JOIN assets a           ON r.asset_id = a.asset_id
JOIN rooms rm           ON a.room_id = rm.room_id
JOIN buildings b        ON rm.building_id = b.building_id
JOIN users u            ON r.user_id = u.user_id
LEFT JOIN technicians t ON r.technician_id = t.technician_id
ORDER BY r.reported_at DESC
"""

BUILDING_SUMMARY_SQL = """
SELECT b.name AS building,
       COUNT(r.request_id)                AS total,
       SUM(r.status IN ('Open', 'In Progress')) AS active,
       COALESCE(SUM(r.cost), 0)           AS total_cost
FROM buildings b
JOIN rooms rm                ON rm.building_id = b.building_id
JOIN assets a                ON a.room_id = rm.room_id
JOIN maintenance_requests r  ON r.asset_id = a.asset_id
GROUP BY b.building_id
ORDER BY total DESC, b.name
"""

TECH_WORKLOAD_SQL = """
SELECT t.full_name, t.specialty, COUNT(r.request_id) AS jobs,
       SUM(r.status = 'Done') AS done
FROM technicians t
LEFT JOIN maintenance_requests r ON r.technician_id = t.technician_id
WHERE t.is_active = 1
GROUP BY t.technician_id
ORDER BY jobs DESC, t.full_name
"""


@app.route("/")
def dashboard():
    db = get_db()
    counts = {t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}
    return render_template("dashboard.html",
                           rows=db.execute(DASHBOARD_SQL).fetchall(),
                           summary=db.execute(BUILDING_SUMMARY_SQL).fetchall(),
                           workload=db.execute(TECH_WORKLOAD_SQL).fetchall(),
                           counts=counts)


# ---------- CRUD on the main table: maintenance_requests ----------
def form_choices():
    db = get_db()
    assets = db.execute("""SELECT a.asset_id,
                                  a.asset_tag || ' ' || a.name || ' (' || b.name || ', room ' || rm.room_number || ')' AS label
                           FROM assets a
                           JOIN rooms rm    ON a.room_id = rm.room_id
                           JOIN buildings b ON rm.building_id = b.building_id
                           WHERE a.status != 'Retired'
                           ORDER BY a.asset_tag""").fetchall()
    users = db.execute("SELECT user_id, full_name AS label FROM users ORDER BY full_name").fetchall()
    techs = db.execute("SELECT technician_id, full_name || ' (' || specialty || ')' AS label "
                       "FROM technicians WHERE is_active = 1 ORDER BY full_name").fetchall()
    return dict(assets=assets, users=users, techs=techs, statuses=STATUSES, priorities=PRIORITIES)


def read_form():
    """Turn the HTML form into a tuple of column values. Empty optional fields become NULL."""
    f = request.form
    tech = f.get("technician_id") or None
    cost = f.get("cost", "").strip()
    resolved = f.get("resolved_at", "").replace("T", " ").strip() or None
    reported = f.get("reported_at", "").replace("T", " ").strip()
    return (int(f["asset_id"]), int(f["user_id"]), int(tech) if tech else None,
            f["issue"].strip(), f["priority"], f["status"],
            reported, resolved, float(cost) if cost else None)


@app.route("/requests")
def request_list():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    sql = """SELECT r.*, a.asset_tag, a.name AS asset_name, u.full_name AS reporter,
                    COALESCE(t.full_name, '-') AS technician
             FROM maintenance_requests r
             JOIN assets a ON r.asset_id = a.asset_id
             JOIN users u  ON r.user_id = u.user_id
             LEFT JOIN technicians t ON r.technician_id = t.technician_id
             WHERE 1 = 1"""
    params = []
    if q:
        sql += " AND (r.issue LIKE ? OR a.name LIKE ? OR a.asset_tag LIKE ? OR u.full_name LIKE ?)"
        params += [f"%{q}%"] * 4
    if status:
        sql += " AND r.status = ?"
        params.append(status)
    rows = get_db().execute(sql + " ORDER BY r.request_id DESC", params).fetchall()
    return render_template("requests.html", rows=rows, q=q, status=status, statuses=STATUSES)


@app.route("/requests/new", methods=["GET", "POST"])
def request_create():
    if request.method == "POST":
        db = get_db()
        try:
            db.execute("""INSERT INTO maintenance_requests
                          (asset_id, user_id, technician_id, issue, priority, status, reported_at, resolved_at, cost)
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", read_form())
            db.commit()
            flash("Request added.", "ok")
            return redirect(url_for("request_list"))
        except (sqlite3.IntegrityError, ValueError) as e:
            flash(f"Could not save: {e}", "error")
    return render_template("request_form.html", item=None, **form_choices())


@app.route("/requests/<int:request_id>")
def request_detail(request_id):
    row = get_db().execute(DASHBOARD_SQL.replace("ORDER BY r.reported_at DESC",
                                                 "WHERE r.request_id = ?"), (request_id,)).fetchone()
    if row is None:
        flash("Request not found.", "error")
        return redirect(url_for("request_list"))
    return render_template("request_detail.html", r=row)


@app.route("/requests/<int:request_id>/edit", methods=["GET", "POST"])
def request_edit(request_id):
    db = get_db()
    item = db.execute("SELECT * FROM maintenance_requests WHERE request_id = ?", (request_id,)).fetchone()
    if item is None:
        flash("Request not found.", "error")
        return redirect(url_for("request_list"))
    if request.method == "POST":
        try:
            db.execute("""UPDATE maintenance_requests
                          SET asset_id = ?, user_id = ?, technician_id = ?, issue = ?, priority = ?,
                              status = ?, reported_at = ?, resolved_at = ?, cost = ?
                          WHERE request_id = ?""", (*read_form(), request_id))
            db.commit()
            flash(f"Request #{request_id} updated.", "ok")
            return redirect(url_for("request_list"))
        except (sqlite3.IntegrityError, ValueError) as e:
            flash(f"Could not save: {e}", "error")
    return render_template("request_form.html", item=item, **form_choices())


@app.route("/requests/<int:request_id>/delete", methods=["POST"])
def request_delete(request_id):
    db = get_db()
    db.execute("DELETE FROM maintenance_requests WHERE request_id = ?", (request_id,))
    db.commit()
    flash(f"Request #{request_id} deleted.", "ok")
    return redirect(url_for("request_list"))


if __name__ == "__main__":
    app.run(debug=True)
