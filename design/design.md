# IT234 Mini Project: topic and database design (final)

## Topic options

| # | Topic | Tables | Why / why not |
|---|---|---|---|
| **1 (recommended)** | **Smart Building Maintenance**: report and track repairs of equipment in campus buildings | buildings, rooms, assets, users, technicians, maintenance_requests | It's the sheet's own lead example, and the sheet's sample rationale rows (Users, Assets, Maintenance_Requests) match it, so the report almost writes itself. It has a clean chain of 1-to-many relationships and a natural main table for CRUD. |
| 2 | E-Sports Team Manager | teams, players, gear, tournaments, match_results | Fun, but match results need two teams per match (two FKs to the same table), which is harder to explain and to JOIN. |
| 3 | Campus Club Event Booking (new idea) | clubs, members, venues, events, registrations | Shows a many-to-many (members to events via registrations), but it's not on the sheet, so you'd write more rationale yourself. |

## Schema (option 1)

6 tables (the sheet asks for at least 5). `users` is the 6th: the sheet's own sample rationale says reporters should be their own table so names aren't repeated in every request. Drop it to get exactly 5 if you prefer, and keep `reporter_name TEXT` in requests instead.

Files: [schema.sql](schema.sql) (SQLite, validated) and [schema.dbml](schema.dbml) (paste into dbdiagram.io for the report's ER picture).

| Table | Column | Type | Constraints |
|---|---|---|---|
| buildings | building_id | INTEGER | PK, autoincrement |
| | name | TEXT | NOT NULL, UNIQUE |
| | address | TEXT | nullable |
| | floors | INTEGER | NOT NULL, CHECK > 0 |
| rooms | room_id | INTEGER | PK |
| | building_id | INTEGER | FK → buildings, NOT NULL, ON DELETE CASCADE |
| | room_number | TEXT | NOT NULL; UNIQUE together with building_id |
| | floor | INTEGER | NOT NULL |
| | room_type | TEXT | NOT NULL (Classroom, Office, Lab, Meeting) |
| assets | asset_id | INTEGER | PK |
| | room_id | INTEGER | FK → rooms, NOT NULL, ON DELETE RESTRICT |
| | asset_tag | TEXT | NOT NULL, UNIQUE (e.g. AC-A101-01) |
| | name | TEXT | NOT NULL |
| | category | TEXT | NOT NULL (Air Con, Projector, Lighting, Computer) |
| | purchase_date | DATE | nullable |
| | status | TEXT | NOT NULL, default 'Working', CHECK in (Working, Broken, Retired) |
| users | user_id | INTEGER | PK |
| | full_name | TEXT | NOT NULL |
| | email | TEXT | NOT NULL, UNIQUE |
| | phone | TEXT | nullable |
| | department | TEXT | nullable |
| technicians | technician_id | INTEGER | PK |
| | full_name | TEXT | NOT NULL |
| | specialty | TEXT | NOT NULL (Electrical, HVAC, IT, Plumbing) |
| | phone | TEXT | NOT NULL, UNIQUE |
| | is_active | INTEGER | NOT NULL, default 1, CHECK in (0,1) |
| **maintenance_requests** (main, CRUD) | request_id | INTEGER | PK |
| | asset_id | INTEGER | FK → assets, NOT NULL |
| | user_id | INTEGER | FK → users, NOT NULL |
| | technician_id | INTEGER | FK → technicians, **nullable** (not assigned yet), ON DELETE SET NULL |
| | issue | TEXT | NOT NULL |
| | priority | TEXT | NOT NULL, default 'Medium', CHECK in (Low, Medium, High, Urgent) |
| | status | TEXT | NOT NULL, default 'Open', CHECK in (Open, In Progress, Done, Cancelled) |
| | reported_at | DATETIME | NOT NULL, default CURRENT_TIMESTAMP |
| | resolved_at | DATETIME | nullable (empty until Done) |
| | cost | REAL | nullable, CHECK >= 0 |

## Relationships (all one-to-many)

- buildings 1 → N rooms
- rooms 1 → N assets
- assets 1 → N maintenance_requests (one asset can break many times; the sheet's own example)
- users 1 → N maintenance_requests (who reported it)
- technicians 1 → N maintenance_requests (who fixes it; optional)

```mermaid
erDiagram
    buildings ||--o{ rooms : contains
    rooms ||--o{ assets : holds
    assets ||--o{ maintenance_requests : "is reported in"
    users ||--o{ maintenance_requests : reports
    technicians |o--o{ maintenance_requests : "is assigned"
```

## JOIN page idea

"Request dashboard": each request with asset name, room, building, reporter and technician, in one query joining all 6 tables (LEFT JOIN on technicians so unassigned requests still show).

## Final decisions (confirmed 9 Dec 2026)

- Topic: Smart Building Maintenance (Richard picked it).
- 6 tables, including users (Richard OK'd it). The report's section 2.2 needs a 6th row.
- Enums stay as drafted. Priority: Low, Medium, High, Urgent. Status: Open, In Progress, Done, Cancelled. Asset status: Working, Broken, Retired.
- cost is in Thai baht.
- Database file: Smart_Office.db, the name in the sheet's deliverables list.
