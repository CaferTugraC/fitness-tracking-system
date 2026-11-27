# Fitness Tracking System

**English** | [Türkçe](./README-TR.md)

A relational database-driven fitness tracking application backed by **Microsoft Access (`.accdb`)**, designed to manage user profiles, personalized workout programs, ordered workout activities, exercise execution logs, and nutrition records.

> **Project Status:** In active development (Core MS Access schema, seed data, automation script, and query scenarios completed; user interface next).

---

## Features

- **User Management:** Store and manage user profiles (ID, name, address, age, gender).
- **Personal Workout Programs:** Create and manage user-specific workout programs with start and end dates.
- **Activity Catalog & Ordered Programs:** Maintain a reusable activity catalog and define ordered activity sequences per workout program.
- **Workout Execution Tracking:** Log completed program activities with date, duration, intensity, and heart rate — supporting repeated executions over time.
- **Nutrition Logging:** Record daily meal entries with meal type, calorie intake, and date.
- **External Views & UI:** *(Planned)* Role/screen-oriented SQL views and a user interface connected directly to the `.accdb` database.

---

## Tech Stack

- **Database:** Microsoft Access (`.accdb`, ACE/Jet SQL)
- **Schema Design:** Entity-Relationship (ER) modeling, normalized to **3NF / BCNF**
- **Application UI:** *TBD*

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
│   ├── 03_views.sql        # Optional (with UI)
│   └── queries/            # Scenario and verification queries (`select`, `update`, `delete`)
└── src/                    # Application source code (Planned)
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
- *Additional runtime/UI prerequisites will be listed here once the application stack is finalized.*

### Database Setup

1. Create an empty Microsoft Access database at `database/fitness-tracking-system.accdb` (ignored by Git).
2. Close Microsoft Access and run the automated setup script from the repository root:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\build_db.ps1 -Mode Rebuild -CleanQueries
   ```
   This runs `sql/00_drop_tables.sql`, `sql/01_create_tables.sql`, applies all 10 MS Access Validation Rules, loads `sql/02_seed_data.sql`, and registers all ordered `-- @query:` entries as native Access Saved Queries.
   *(Alternatively, each SQL statement in `sql/` can be executed manually one by one in MS Access SQL View.)*

### Running the Application

*Instructions will be added in the UI implementation phase.*

---

## Roadmap

- [x] Conceptual ER design, relational schema mapping, and 3NF/BCNF verification
- [x] Core Turkish documentation (`docs/tr/`) and ADR-001
- [x] Data dictionary and SQL naming/constraint finalization
- [x] Core MS Access SQL scripts (`00_drop_tables.sql`, `01_create_tables.sql`, `02_seed_data.sql`), `scripts/build_db.ps1`, and `.accdb` setup
- [x] Query scenarios (`sql/queries/`)
- [ ] User interface (`src/`) and optional External Views (`sql/03_views.sql`, recommended for abstracting multi-table joins in the UI)
- [ ] English documentation sync (`docs/en/`)

---

## License

This project is licensed under the [MIT License](./LICENSE).
