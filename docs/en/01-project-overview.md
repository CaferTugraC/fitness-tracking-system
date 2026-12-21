<!-- Source: docs/tr/01-proje-genel-bakis.md, synced at: 3e4186a -->

# Project Overview and Roadmap

## 1. Project Scenario

Each user has a unique ID number, first name, last name, address, age, and gender. Users have personal workout programs, and each workout program has a unique ID number and name. Each workout program is assigned to a specific user and contains a list of activities to be performed in a specific order. Users perform the activities included in their workout programs. For each performed activity, the exercise duration, intensity, and heart rate are recorded. Users can also have multiple nutrition records. Each nutrition record includes calorie intake, meal type, and date.

## 2. Technical Architecture and Database Approach

- **Target DBMS:** Microsoft Access (`.accdb`) — the database file is kept at `database/fitness-tracking-system.accdb` and excluded from version control via `.gitignore`; the application interface communicates through this file.
- **Single Source of Truth:** All schema, seed data, view, and query definitions are maintained under version control in the `sql/` directory; the `.accdb` file is built and synchronized from these SQL scripts using `scripts/build_db.ps1`.
- **Application Interface:** Two independent Python 3 UI options connect to the `.accdb` database via `pyodbc` (64-bit Access ODBC driver): the Flask web UI (`src/fitness_ui/`, default) and the Streamlit UI (`src/streamlit_ui/`, alternative).

### Planned `sql/` and `scripts/` Structure

Setup scripts that build the database are separated from scenario and test queries:

```text
sql/
├── 00_drop_tables.sql          # [Reset] DROP TABLE statements in reverse dependency order
├── 01_create_tables.sql        # [Setup 1] CREATE TABLE (DDL) definitions for all 6 tables
├── 02_seed_data.sql            # [Setup 2] Initial and sample INSERT data (DML)
├── 03_views.sql                # [Setup 3] External Views definitions (optional, not yet implemented)
└── queries/                    # [Scenario and Test Queries]
    ├── select_queries.sql      # Designed SELECT scenarios (QS-01..QS-04)
    ├── update_queries.sql      # Designed UPDATE scenarios (QS-05..QS-07)
    └── delete_queries.sql      # Designed DELETE scenarios (QS-08..QS-10)
scripts/
└── build_db.ps1                # Setup, validation rules, and saved query sync via MS Access DAO (DAO.DBEngine.120)
```

## 3. Project Roadmap

| Phase | Stage | Target Deliverables | Status |
|---|---|---|---|
| **Phase 1** | Design Decisions & Documentation | ER design, relational schema, 3NF analysis, core `docs/tr/` documentation, data dictionary, and finalized design decisions | Completed |
| **Phase 2** | Core Database Setup | `sql/00_drop_tables.sql`, `01_create_tables.sql`, `02_seed_data.sql`, `scripts/build_db.ps1`, and `.accdb` setup (tables, 10 validation rules, 50 ordered saved queries) | Completed |
| **Phase 3** | Query Scenarios & Testing | [05-query-scenarios.md](./05-query-scenarios.md), `sql/queries/` (`4 SELECT`, `3 UPDATE`, `3 DELETE`), and verification of 60 saved queries on `.accdb` | Completed |
| **Phase 4** | User Interface *(+ Optional External Views)* | User interface communicating with the `.accdb` database (`src/fitness_ui/` and `src/streamlit_ui/`); `sql/03_views.sql` (`EV-xx`) remains optional and is not yet implemented | Completed *(External Views optional / not implemented)* |
| **Phase 5** | Translation (`docs/en/`) & Release Preparation | Synchronization of `docs/en/` translations, final verification of `.accdb` and documentation | Next |

## 4. Status of Design Decisions

Design decisions finalized and still open for the SQL and UI phases:

- [x] SQL table and column naming standard: English `snake_case`
- [x] Primary key strategy: manual `users.user_id` (`TEXT(20)`), composite PK for `program_activities` (`LONG`, `INTEGER`), `AUTOINCREMENT` for the other 4 tables
- [x] `Age` field: stored directly as `age` (`INTEGER`) in accordance with the scenario
- [x] Delete policy: `ON DELETE RESTRICT` deliberately enforced on all FKs (intentional cascading deletes are handled in the application layer with explicit user confirmation)
- [x] Column value constraints and units: `intensity_rpe` (`1–10` RPE), `duration_minutes` (minutes), `meal_type` (`Breakfast`, `Lunch`, `Dinner`, `Snack`, `Other`), date fields as `DATETIME` — see [04-data-dictionary.md](./04-data-dictionary.md) for details
- [x] UI programming language and platform: Python 3 + `pyodbc` (64-bit Access ODBC); Flask web UI (`src/fitness_ui/`, default) and Streamlit UI (`src/streamlit_ui/`, alternative)
- [ ] Optional External Views scope (`sql/03_views.sql` — optional, not yet implemented)
