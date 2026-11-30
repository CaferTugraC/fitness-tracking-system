# Fitness Tracking System

**English** | [Türkçe](./README-TR.md)

A relational database-driven fitness tracking application backed by **Microsoft Access (`.accdb`)**, designed to manage user profiles, personalized workout programs, ordered workout activities, exercise execution logs, and nutrition records.

> **Project Status:** In active development (Core MS Access schema, seed data, automation script, query scenarios, and user interface options completed; optional External Views not yet implemented; English documentation sync next).

---

## Features

- **User Management:** Store and manage user profiles (ID, name, address, age, gender).
- **Personal Workout Programs:** Create and manage user-specific workout programs with start and end dates.
- **Activity Catalog & Ordered Programs:** Maintain a reusable activity catalog and define ordered activity sequences per workout program.
- **Workout Execution Tracking:** Log completed program activities with date, duration, intensity, and heart rate — supporting repeated executions over time.
- **Nutrition Logging:** Record daily meal entries with meal type, calorie intake, and date.
- **User Interface & Optional External Views:** Two independent user interface options (Flask and Streamlit) connected directly to the `.accdb` database; role/screen-oriented SQL views (`sql/03_views.sql`) remain optional and are not yet implemented.

---

## Tech Stack

- **Database:** Microsoft Access (`.accdb`, ACE/Jet SQL)
- **Schema Design:** Entity-Relationship (ER) modeling, normalized to **3NF / BCNF**
- **Application UIs (`src/`):** Two independent Python 3 options connecting to the same `.accdb` via the 64-bit Access ODBC driver (`pyodbc`):
  - **Flask Web UI (Default):** `src/fitness_ui/` + `src/run.py`
  - **Streamlit UI (Alternative):** `src/streamlit_ui/`

---

## Repository Structure

```text
.
├── docs/                   # Project documentation (tr/ source, en/ translations)
│   ├── README.md           # Documentation index and translation policy
│   ├── tr/                 # Source documentation (Turkish)
│   ├── en/                 # Translated documentation (English, synced before release)
│   └── diagrams/           # Final ER and schema diagrams
├── scripts/                # Database build, validation, and Access query sync scripts
│   ├── README.md           # Quick-start commands (TR / EN)
│   └── build_db.ps1
├── sql/                    # Single source of truth for database scripts
│   ├── 00_drop_tables.sql
│   ├── 01_create_tables.sql
│   ├── 02_seed_data.sql
│   ├── 03_views.sql        # Optional (not yet implemented)
│   └── queries/            # Scenario and verification queries (`select`, `update`, `delete`)
└── src/                    # Independent user interface options
    ├── run.py              # Flask UI entry point
    ├── requirements.txt    # Flask UI dependencies
    ├── fitness_ui/         # Flask web UI package (default)
    └── streamlit_ui/       # Streamlit UI (alternative: app.py, db.py, requirements.txt)
```

---

## Documentation

All architecture, requirements, database design, normalization analysis, and Architecture Decision Records (ADRs) live in [`docs/`](./docs/README.md).

- Documentation Index & Translation Rules: [docs/README.md](./docs/README.md#english)
- Database Automation Script Guide: [scripts/README.md](./scripts/README.md#english)

---

## Getting Started

### Prerequisites

- Microsoft Access (or Microsoft Access Database Engine for `.accdb` connectivity)
- Python 3.10+ (64-bit) and the 64-bit *Microsoft Access Driver (\*.mdb, \*.accdb)* ODBC driver

### Database Setup

1. Clone the repository. The database file `database/fitness-tracking-system.accdb` is ignored by Git; the script below creates it if it does not exist.
2. Close Microsoft Access and run the automated setup script from the repository root:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode Rebuild -CleanQueries
   ```
   This runs `sql/00_drop_tables.sql`, `sql/01_create_tables.sql`, applies all 10 MS Access Validation Rules, loads `sql/02_seed_data.sql`, and registers all ordered `-- @query:` entries as native Access Saved Queries.
   *(Alternatively, each SQL statement in `sql/` can be executed manually one by one in MS Access SQL View.)*

### Running the Application

The project provides two independent UI options backed by the same `.accdb` database. Close MS Access first (the `.accdb` must not be locked) and create a virtual environment from the repository root:

```powershell
py -3 -m venv .venv
```

#### Option 1: Flask Web UI (Default)

```powershell
.\.venv\Scripts\python -m pip install -r src\requirements.txt
.\.venv\Scripts\python src\run.py
```

Then open <http://127.0.0.1:5000>.
Optional environment variables: `FTS_DB_PATH` (alternative `.accdb` path), `FTS_PORT`, `FTS_DEBUG=1`.

Screens: dashboard, users (with intentional cascade delete), activity catalog, workout programs with ordered steps, workout logs (date restricted to the program range, steps restricted to the selected program), meals, and the QS-01..QS-04 reports read directly from `sql/queries/select_queries.sql`.

#### Option 2: Streamlit UI (Alternative)

```powershell
.\.venv\Scripts\python -m pip install -r src\streamlit_ui\requirements.txt
.\.venv\Scripts\python -m streamlit run src\streamlit_ui\app.py
```

Then open <http://localhost:8501>. The `FTS_DB_PATH` environment variable is also supported here.

#### Database Connection Check

**Cannot connect to the database?** Run the setup check; it reports the Python bitness, the detected Access ODBC driver and the exact problem with its fix:

```powershell
.\.venv\Scripts\python src\run.py --check
```

The most common cause is a missing Access ODBC driver for your Python bitness: Python and Office must have the same bitness. With no Office/Access, or with 32-bit Office and 64-bit Python, install the 64-bit [Microsoft Access Database Engine 2016](https://www.microsoft.com/en-us/download/details.aspx?id=54920) (`accessdatabaseengine_X64.exe /quiet` if 32-bit Office is installed), or use 32-bit Python.

---

## Roadmap

- [x] Conceptual ER design, relational schema mapping, and 3NF/BCNF verification
- [x] Core Turkish documentation (`docs/tr/`) and ADR-001
- [x] Data dictionary and SQL naming/constraint finalization
- [x] Core MS Access SQL scripts (`00_drop_tables.sql`, `01_create_tables.sql`, `02_seed_data.sql`), `scripts/build_db.ps1`, and `.accdb` setup
- [x] Query scenarios (`sql/queries/`)
- [x] User interface (`src/` — Flask and Streamlit options completed)
- [ ] Optional External Views (`sql/03_views.sql`, not yet implemented — optional for abstracting multi-table joins in the UI)
- [ ] English documentation sync (`docs/en/`)

---

## License

This project is licensed under the [MIT License](./LICENSE).
