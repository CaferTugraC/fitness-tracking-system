<!-- Source: docs/tr/03-veritabani-tasarimi.md, synced at: 3e4186a -->

# Database Design

This document presents the conceptual (ER), logical (relational schema and 3NF normalization), and Microsoft Access implementation-level design decisions for the Fitness Tracking Database Project.

> **ER Diagrams:** [er-diagram-en.png](../diagrams/er-diagram-en.png) (English) | [er-diagram-tr.png](../diagrams/er-diagram-tr.png) (Turkish)

---

## 1. Conceptual Design (ER Model)

### 1.1 Entities and Attributes

| Entity | Type | Primary / Partial Key | Other Attributes |
|---|---|---|---|
| **User** | Strong Entity | `ID` *(PK)* | `Name`, `Surname`, `Age`, `Address`, `Gender` |
| **Workout Program** | Strong Entity | `ProgramID` *(PK)* | `Program Name`, `Start Date`, `End Date` |
| **Meal** | Strong Entity | `MealID` *(PK)* | `Meal Type`, `Calories`, `Date` |
| **Activity** | Strong Entity | `ActivityID` *(PK)* | `Activity Name` |
| **Program Activity** | **Weak Entity** | `OrderNo` *(Partial Key)* | *(Identifying owner entity: `Workout Program`)* |
| **Activity Detail** | Strong Entity | `ActivityDetailID` *(PK)* | `Date`, `Intensity`, `Heart Rate`, `Duration` |

### 1.2 Relationships and Cardinalities

| Relationship | Connected Entities | Cardinality | Type / Notes |
|---|---|---|---|
| **Consumes** | `User` — `Meal` | `1 : N` | A user can have multiple nutrition records. |
| **Has** | `User` — `Workout Program` | `1 : N` | Each workout program belongs to a single user; a user can have multiple programs. |
| **Contains** | `Workout Program` — `Program Activity` | `1 : N` | **Identifying relationship** (double diamond); total participation on the `Program Activity` side (double line). |
| **Is Included** | `Program Activity` — `Activity` | `N : 1` | Each program step references a single activity from the catalog; an activity can be used in many program steps. |
| **Is Performed** | `Program Activity` — `Activity Detail` | `1 : N` | A program activity can be performed and logged in detail multiple times on different dates. |

> **Architectural Rationale:** The rationale for choosing the `Program Activity` weak entity and `Activity Detail` structure instead of a ternary relationship is detailed in [ADR-001](./adr/001-program-activity-weak-entity.md).

---

## 2. 7-Step ER-to-Relational Mapping

1. **Step 1 (Strong Entities):** A table is created for each of `User`, `Workout Program`, `Meal`, `Activity`, and `Activity Detail`, with their respective primary keys (PK) assigned.
2. **Step 2 (Weak Entities):** A table is created for `Program Activity`. The primary key of the owner entity `Workout Program` (`ProgramID`) is added as a foreign key (FK) and combined with the partial key (`OrderNo`) to form the composite primary key `(ProgramID, OrderNo)`.
3. **Step 3 (Binary 1:1 Relationships):** There are no `1:1` relationships in the diagram.
4. **Step 4 (Binary 1:N Relationships):** The PK of the `1` side is added as an FK to the table on the `N` side:
   - `Consumes`: `User.ID` → `Meal.ID (FK)`
   - `Has`: `User.ID` → `Workout Program.ID (FK)`
   - `Is Included`: `Activity.ActivityID` → `Program Activity.ActivityID (FK)`
   - `Is Performed`: `Program Activity(ProgramID, OrderNo)` → `Activity Detail(ProgramID, OrderNo) (Composite FK)`
5. **Step 5 (Binary M:N Relationships):** Because the Program–Activity relationship is already modeled as a weak entity (`Program Activity`), no additional M:N junction table is required.
6. **Step 6 (Multivalued Attributes):** There are no multivalued attributes in the diagram.
7. **Step 7 (N-ary Relationships):** There are no N-ary relationships in the diagram (see [ADR-001](./adr/001-program-activity-weak-entity.md)).

---

## 3. Logical Schema (Relational Tables)

1. **`User`** (`ID` [PK], `Name`, `Surname`, `Age`, `Address`, `Gender`)
2. **`Workout Program`** (`ProgramID` [PK], `ID` [FK → `User.ID`], `Program Name`, `Start Date`, `End Date`)
3. **`Meal`** (`MealID` [PK], `ID` [FK → `User.ID`], `Meal Type`, `Calories`, `Date`)
4. **`Activity`** (`ActivityID` [PK], `Activity Name`)
5. **`Program Activity`** (`ProgramID` [PK, FK → `Workout Program.ProgramID`], `OrderNo` [PK], `ActivityID` [FK → `Activity.ActivityID`])
6. **`Activity Detail`** (`ActivityDetailID` [PK], `ProgramID` [FK], `OrderNo` [FK] → `Program Activity(ProgramID, OrderNo)`, `Date`, `Intensity`, `Heart Rate`, `Duration`)

### Referential Integrity (FK → PK) Summary

| Source Table (FK) | Target Table (PK) |
|---|---|
| `Workout Program.ID` | `User.ID` |
| `Meal.ID` | `User.ID` |
| `Program Activity.ProgramID` | `Workout Program.ProgramID` |
| `Program Activity.ActivityID` | `Activity.ActivityID` |
| `Activity Detail.(ProgramID, OrderNo)` | `Program Activity.(ProgramID, OrderNo)` |

---

## 4. Normalization Analysis (1NF → 2NF → 3NF → BCNF)

### 4.1 1NF (First Normal Form)
- Every cell holds an atomic (single) value; there are no repeating column groups (e.g., comma-separated activity lists inside a program or repeating meal columns inside a user).
- Every table has a unique primary key.
- *Note:* Because `Address` is kept as a single piece of information per the scenario, it is treated as atomic text; it can be decomposed if city/district-level querying is ever needed.

### 4.2 2NF (Second Normal Form)
- Partial dependencies cannot occur in the 5 tables with single-column PKs (`User`, `Workout Program`, `Meal`, `Activity`, `Activity Detail`).
- In `Program Activity(ProgramID, OrderNo)`, which has a composite PK, the sole non-PK column `ActivityID` depends on the entire `(ProgramID, OrderNo)` pair rather than on a single part of the key. Attributes that depend only on `ProgramID`, such as `Program Name`, are not stored in this table.

### 4.3 3NF (Third Normal Form) and BCNF
- No non-PK column determines another non-PK column in any table (there are no transitive dependencies):
  - Because `ID` is not stored in `Activity Detail`, the transitive dependency `ActivityDetailID → ProgramID → ID` is prevented.
  - Because `Activity Name` is not stored in `Program Activity`, the transitive dependency `(ProgramID, OrderNo) → ActivityID → Activity Name` is prevented.
  - User attributes are not duplicated in `Workout Program` or `Meal`.
- Because every determinant of every functional dependency is a superkey, the schema also satisfies **BCNF**.

| Table | PK | 1NF | 2NF | 3NF | BCNF |
|---|---|---:|---:|---:|---:|
| `User` | `ID` | ✓ | ✓ | ✓ | ✓ |
| `Workout Program` | `ProgramID` | ✓ | ✓ | ✓ | ✓ |
| `Meal` | `MealID` | ✓ | ✓ | ✓ | ✓ |
| `Activity` | `ActivityID` | ✓ | ✓ | ✓ | ✓ |
| `Program Activity` | `(ProgramID, OrderNo)` | ✓ | ✓ | ✓ | ✓ |
| `Activity Detail` | `ActivityDetailID` | ✓ | ✓ | ✓ | ✓ |

---

## 5. External Views

> **Status:** Remains **optional** and **not yet implemented** (`sql/03_views.sql` has not been created). It is not required for core database or user interface functionality; it may be added later to abstract multi-table `JOIN` queries in the UI, simplify data access, and improve maintainability.

---

## 6. Microsoft Access (`.accdb`) Platform Constraints and Implementation Notes

The following technical limits and rules of the MS Access (ACE/Jet SQL) engine are observed when authoring SQL scripts and the data validation architecture:

1. **Delete policies (`ON DELETE`):** MS Access supports only `RESTRICT` (default) and `ON DELETE CASCADE`; it does not support `ON DELETE SET NULL` or `ON DELETE SET DEFAULT`. In this project, **`RESTRICT`** is deliberately chosen for all relationships to protect data integrity.
2. **`CHECK` constraints:** Standard MS Access SQL View (ANSI-89) does not support `CHECK (...)` clauses inside `CREATE TABLE`. Therefore, value range and category constraints (`intensity_rpe` `1–10`, `> 0`, `meal_type` list, `end_date >= start_date`) are defined in [04-data-dictionary.md](./04-data-dictionary.md) and enforced through Access table Validation Rules and the application layer.
3. **`CREATE TRIGGER` limitation:** MS Access does not support standard SQL `CREATE TRIGGER` syntax. Multi-table rules (e.g., ensuring `activity_details.activity_date` falls within the related program's `start_date`–`end_date` range) are validated in the application layer.
4. **32-bit `LONG` limit:** Because `LONG` in MS Access stores at most a 32-bit signed integer (~2.14 billion), `users.user_id` is defined as `TEXT(20)` to prevent overflow with long user ID numbers.
5. **Date type and literals:** MS Access uses `DATETIME` as its single type for both date and date-time values; date literals in SQL statements are written in `#YYYY-MM-DD#` format.
6. **Single-row `INSERT` and parenthesized `JOIN`:** Each record is written as a separate `INSERT INTO ... VALUES (...);` statement; `JOIN` expressions involving 3 or more tables are constructed with nested parentheses.
7. **Table dependency order and seed data:** In `01_create_tables.sql`, tables are ordered from parent to child (`users` / `activities` → `workout_programs` / `meals` → `program_activities` → `activity_details`). `02_seed_data.sql` includes enough sample records so that meaningful data remains in every table even after running delete test scenarios.
