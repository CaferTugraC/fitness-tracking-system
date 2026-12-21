<!-- Source: docs/tr/02-gereksinimler.md, synced at: 3e4186a -->

# System Requirements and Business Rules

This document defines the functional requirements (`FR`), business rules (`BR`), non-functional requirements (`NFR`), and external views (`EV`) of the Fitness Tracking Database Project using unique identifiers.

---

## 1. Functional Requirements (`FR`)

| ID | Requirement | Description |
|---|---|---|
| **FR-01** | User Management | The system must be able to store, update, and query each user's unique ID number, first name, last name, address, age, and gender. |
| **FR-02** | Workout Program Management | The system must be able to create and manage personal workout programs assigned to a specific user, each with a unique ID number, program name, start date, and end date. |
| **FR-03** | Activity Catalog Management | The system must be able to define core activities (exercises) independent of workout programs, each with a unique ID number and name. |
| **FR-04** | Ordered Program Activity Definition | The system must be able to define a list of activities to be performed in a specific order (`OrderNo`) for each workout program. |
| **FR-05** | Performed Activity Logging | As users perform the activities included in their workout programs, the system must record the date, exercise duration, intensity, and heart rate. The same program activity must be loggable multiple times on different occasions. |
| **FR-06** | Nutrition Record Management | The system must be able to maintain multiple nutrition records (`Meal`) per user, including calorie intake, meal type, and date. |
| **FR-07** | Core Data Operations and Reporting | The system must support `SELECT`, `INSERT`, `UPDATE`, and `DELETE` operations on the data. |
| **FR-08** | User Interface *(Phase 4 — Completed)* | Provides a user interface (`src/fitness_ui/` Flask and `src/streamlit_ui/` Streamlit options) that communicates with the database (`.accdb`) to perform core operations. |

---

## 2. Business Rules (`BR`)

| ID | Rule | Enforcement Layer |
|---|---|---|
| **BR-01** | Each workout program can be assigned to only one user; a user may have multiple personal workout programs (`1:N`). | Database Schema (`Workout Program.ID FK`) |
| **BR-02** | Within a workout program, each order number (`OrderNo`) is unique to that program and corresponds to exactly one activity. | Database Schema (`Program Activity` composite PK `(ProgramID, OrderNo)` + `ActivityID FK`) |
| **BR-03** | Users can perform only the activities defined within the contents of the corresponding workout program under that program. | Database Schema (`Activity Detail` composite FK `(ProgramID, OrderNo) → Program Activity`) |
| **BR-04** | Each performed activity record is associated exclusively with the owner of its workout program through that program; conflicting records cannot be entered into another user's program. | Database Schema (acyclic chain: `Activity Detail → Program Activity → Workout Program → User`) + Application Authorization |
| **BR-05** | A user can have multiple nutrition records; each nutrition record belongs to a single user (`1:N`). | Database Schema (`Meal.ID FK`) |
| **BR-06** | Value range and date validation rules (`intensity_rpe` `1–10`, `duration_minutes > 0`, `calories > 0`, `heart_rate > 0`, `end_date >= start_date`, `activity_details.activity_date` within the program's date range, allowed `meal_type` list). | Access Table Validation Rule + Application Layer *(see [04-data-dictionary.md](./04-data-dictionary.md))* |

---

## 3. Non-Functional Requirements (`NFR`)

| ID | Category | Requirement |
|---|---|---|
| **NFR-01** | Data Integrity & Normalization | The relational database schema must satisfy at least **Third Normal Form (3NF)** (**BCNF** in the current design), and all referential integrity rules must be enforced via PK/FK constraints. |
| **NFR-02** | Platform Compatibility | All SQL definitions and queries must be fully compatible with **Microsoft Access (`.accdb`)** (ACE/Jet SQL) syntax. |
| **NFR-03** | Single Source of Truth & Version Control | All DDL/DML SQL statements must be stored in organized files under `sql/`; setup SQL scripts (`00_`, `01_`, `02_`, `03_`) must be separated from scenario and test queries (`sql/queries/`), and the `.accdb` database must be reproducible via `scripts/build_db.ps1`. |
| **NFR-04** | Bilingual Documentation | Documentation is authored in `docs/tr/` as the source and synchronized with `docs/en/` before release. |

---

## 4. External Views (`EV`)

> **Status:** Remains **optional** and **not yet implemented** (`sql/03_views.sql` has not been created). It is not required for core database or user interface functionality; it may be added later (`EV-01`, `EV-02`, ...) to abstract multi-table `JOIN` logic in the UI, simplify data access, and improve maintainability.

---

## 5. Query Scenarios (`QS`)

Detailed SQL definitions, MS Access verification results, and the `ON DELETE RESTRICT` negative verification test are documented in [05-query-scenarios.md](./05-query-scenarios.md).

| ID | Type | Saved Query Name | Summary |
|---|---|---|---|
| **QS-01** | `SELECT` | `04_select_01_program_schedule` | Lists users' workout programs and ordered activity schedules (`4`-table `INNER JOIN`). |
| **QS-02** | `SELECT` | `04_select_02_user_workout_summary` | Produces a per-user summary of session count, total duration, average intensity, and maximum heart rate for November 2026. |
| **QS-03** | `SELECT` | `04_select_03_daily_calorie_intake` | Reports users' daily total calorie intake of `1000` kcal or more along with meal counts (`GROUP BY`, `HAVING`). |
| **QS-04** | `SELECT` | `04_select_04_unlogged_program_steps` | Lists program activity steps that have been added to programs but do not yet have any execution logs (`LEFT JOIN`, `IS NULL`). |
| **QS-05** | `UPDATE` | `05_update_01_user_address` | Updates the street address of a specific user. |
| **QS-06** | `UPDATE` | `05_update_02_extend_program_end_date` | Extends the end date of a specific workout program in compliance with the `[end_date] >= [start_date]` rule. |
| **QS-07** | `UPDATE` | `05_update_03_activity_detail_metrics` | Corrects the duration, intensity (`RPE`), and heart rate values of a performed workout record. |
| **QS-08** | `DELETE` | `06_delete_01_meal_record` | Deletes a single erroneously entered nutrition record. |
| **QS-09** | `DELETE` | `06_delete_02_activity_detail_record` | Deletes a specific performed workout record. |
| **QS-10** | `DELETE` | `06_delete_03_unused_program_activity` | Deletes a program step with no workout logs using its composite PK in compliance with `ON DELETE RESTRICT`. |

---

## 6. Traceability Matrix

| Requirement / Rule | Satisfying SQL Table | Database Mechanism | SQL File |
|---|---|---|---|
| `FR-01` | `users` | `PK(user_id)` | `sql/01_create_tables.sql` |
| `FR-02`, `BR-01` | `workout_programs` | `PK(program_id)`, `FK(user_id)` | `sql/01_create_tables.sql` |
| `FR-03` | `activities` | `PK(activity_id)`, `UNIQUE(activity_name)` | `sql/01_create_tables.sql` |
| `FR-04`, `BR-02` | `program_activities` | Composite `PK(program_id, order_no)`, `FK(program_id)`, `FK(activity_id)` | `sql/01_create_tables.sql` |
| `FR-05`, `BR-03`, `BR-04` | `activity_details` | `PK(activity_detail_id)`, Composite `FK(program_id, order_no)` | `sql/01_create_tables.sql` |
| `FR-06`, `BR-05` | `meals` | `PK(meal_id)`, `FK(user_id)` | `sql/01_create_tables.sql` |
| `BR-06` | All relevant tables | MS Access `Validation Rule` + Application Layer | `scripts/build_db.ps1` |
| `FR-07`, `QS-01`–`QS-04` | All tables | `SELECT` (`INNER JOIN`, `LEFT JOIN`, `GROUP BY`, `HAVING`) | `sql/queries/select_queries.sql` |
| `FR-07`, `QS-05`–`QS-07` | `users`, `workout_programs`, `activity_details` | `UPDATE` + `Validation Rule` verification | `sql/queries/update_queries.sql` |
| `FR-07`, `QS-08`–`QS-10` | `meals`, `activity_details`, `program_activities` | `DELETE` + `ON DELETE RESTRICT` | `sql/queries/delete_queries.sql` |
