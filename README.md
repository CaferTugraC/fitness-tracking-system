# Fitness Tracking System

A relational database-driven fitness tracking application backed by **Microsoft Access (`.accdb`)**, designed to manage user profiles, personalized workout programs, ordered workout activities, exercise execution logs, and nutrition records.

> **Project Status:** In active development (Database design & documentation phase).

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
├── sql/                    # Single source of truth for database scripts
│   ├── 00_drop_tables.sql
│   ├── 01_create_tables.sql
│   ├── 02_seed_data.sql
│   ├── 03_views.sql        # Planned
│   └── queries/            # Scenario and verification queries (Planned)
└── src/                    # Application source code (Planned)
```

---

## Documentation

All architecture, requirements, database design, normalization analysis, and Architecture Decision Records (ADRs) live in [`docs/`](./docs/README.md).

- Documentation Index & Translation Rules: [docs/README.md](./docs/README.md)

---

## Getting Started

### Prerequisites

- Microsoft Access (or Microsoft Access Database Engine for `.accdb` connectivity)
- *Additional runtime/UI prerequisites will be listed here once the application stack is finalized.*

### Database Setup

1. Create a new Microsoft Access database (`.accdb`).
2. Execute the core SQL scripts in order:
   1. `sql/01_create_tables.sql` — Create tables and referential integrity constraints.
   2. `sql/02_seed_data.sql` — Populate initial sample data.
   3. `sql/03_views.sql` — Create external views *(planned)*.

### Running the Application

*Instructions will be added in the UI implementation phase.*

---

## Roadmap

- [x] Conceptual ER design, relational schema mapping, and 3NF/BCNF verification
- [x] Core Turkish documentation (`docs/tr/`) and ADR-001
- [x] Data dictionary and SQL naming/constraint finalization
- [ ] Core MS Access SQL scripts (`01_create_tables.sql`, `02_seed_data.sql`) and `.accdb` setup
- [ ] Query scenarios (`sql/queries/`)
- [ ] External views (`sql/03_views.sql`)
- [ ] User interface (`src/`)
- [ ] English documentation sync (`docs/en/`)

---

## License

This project is licensed under the [MIT License](./LICENSE).
