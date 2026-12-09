-- Copied from design/schema.sql (draft). seed.py runs this to build the database.
DROP TABLE IF EXISTS maintenance_requests; DROP TABLE IF EXISTS technicians; DROP TABLE IF EXISTS users; DROP TABLE IF EXISTS assets; DROP TABLE IF EXISTS rooms; DROP TABLE IF EXISTS buildings;
-- Smart Building Maintenance (IT234 Mini Project) - SQLite schema draft
PRAGMA foreign_keys = ON;

CREATE TABLE buildings (
    building_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL UNIQUE,
    address       TEXT,
    floors        INTEGER NOT NULL CHECK (floors > 0)
);

CREATE TABLE rooms (
    room_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    building_id   INTEGER NOT NULL REFERENCES buildings(building_id) ON DELETE CASCADE,
    room_number   TEXT    NOT NULL,
    floor         INTEGER NOT NULL,
    room_type     TEXT    NOT NULL,            -- Classroom, Office, Lab, Meeting
    UNIQUE (building_id, room_number)
);

CREATE TABLE assets (
    asset_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id       INTEGER NOT NULL REFERENCES rooms(room_id) ON DELETE RESTRICT,
    asset_tag     TEXT    NOT NULL UNIQUE,     -- e.g. AC-A101-01
    name          TEXT    NOT NULL,
    category      TEXT    NOT NULL,            -- Air Con, Projector, Lighting, Computer...
    purchase_date DATE,
    status        TEXT    NOT NULL DEFAULT 'Working'
                  CHECK (status IN ('Working','Broken','Retired'))
);

CREATE TABLE users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name     TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    phone         TEXT,
    department    TEXT
);

CREATE TABLE technicians (
    technician_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name     TEXT    NOT NULL,
    specialty     TEXT    NOT NULL,            -- Electrical, HVAC, IT, Plumbing
    phone         TEXT    NOT NULL UNIQUE,
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1))
);

-- Main table (full CRUD on the website)
CREATE TABLE maintenance_requests (
    request_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id      INTEGER NOT NULL REFERENCES assets(asset_id) ON DELETE RESTRICT,
    user_id       INTEGER NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    technician_id INTEGER          REFERENCES technicians(technician_id) ON DELETE SET NULL,
    issue         TEXT    NOT NULL,
    priority      TEXT    NOT NULL DEFAULT 'Medium'
                  CHECK (priority IN ('Low','Medium','High','Urgent')),
    status        TEXT    NOT NULL DEFAULT 'Open'
                  CHECK (status IN ('Open','In Progress','Done','Cancelled')),
    reported_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at   DATETIME,
    cost          REAL    CHECK (cost IS NULL OR cost >= 0)
);
