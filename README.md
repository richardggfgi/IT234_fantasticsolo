# IT234 Mini Project: Smart Building Maintenance

Flask + SQLite web app for reporting and tracking equipment repairs in campus buildings.

IT234 Introduction to Database, Mini Project. Group: fantastic solo (section 228B).

## Run it
Needs Python 3.10+.
```
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py      # builds Smart_Office.db from schema.sql with 12 mock rows per table
python app.py       # open http://127.0.0.1:5000
python test_smoke.py  # optional: checks every page and the CRUD flow
```

## Files
- `app.py`: Flask routes. Dashboard (JOIN queries) and CRUD for `maintenance_requests`.
- `config.py`: database file name, status and priority lists (change them in one place).
- `schema.sql`: the 6 tables with PK, FK, types and constraints.
- `seed.py`: inserts the mock data.
- `Smart_Office.db`: the SQLite database (re-create any time with `python seed.py`).
- `templates/`: HTML pages (Tailwind CSS from CDN).
- `design/`: ER diagram (`er_diagram.png`), DBML schema and design notes.

## Pages
- `/` Dashboard: all requests joined across 6 tables, requests per building, technician workload.
- `/requests` list with search and status filter; `/requests/new` create; `/requests/<id>` detail;
  `/requests/<id>/edit` update; Delete button on the list.
