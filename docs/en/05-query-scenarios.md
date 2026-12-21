<!-- Source: docs/tr/05-sorgu-senaryolari.md, synced at: 3e4186a -->

# Query Scenarios and Test Queries

This document defines the `SELECT`, `UPDATE`, and `DELETE` scenarios (`QS-01`–`QS-10`) running against the Fitness Tracking System's Microsoft Access (`.accdb`) database, along with the `ON DELETE RESTRICT` referential integrity verification test.

All executable queries are maintained as a single source of truth in the files below and registered as ordered MS Access saved queries (`QueryDefs`) inside `database/fitness-tracking-system.accdb` via `scripts/build_db.ps1 -Mode SaveQueries` (or `-Mode Rebuild -CleanQueries`):

- `sql/queries/select_queries.sql` (`04_select_01_...` – `04_select_04_...`)
- `sql/queries/update_queries.sql` (`05_update_01_...` – `05_update_03_...`)
- `sql/queries/delete_queries.sql` (`06_delete_01_...` – `06_delete_03_...`)

> **MS Access (ACE/Jet SQL) Compatibility Rules:**
> - `JOIN` clauses involving 3 or more tables use nested parentheses.
> - Date literals are written in `#YYYY-MM-DD#` format.
> - All updates comply with the 10 `Validation Rule` constraints in [04-data-dictionary.md](./04-data-dictionary.md), and all deletes comply with the `ON DELETE RESTRICT` rule.

---

## 1. `SELECT` Scenarios (`sql/queries/select_queries.sql`)

### QS-01 — Users' Workout Programs and Ordered Activity Schedule
- **Saved Query Name:** `04_select_01_program_schedule`
- **Related Requirements / Rules:** `FR-01`, `FR-02`, `FR-03`, `FR-04`, `BR-01`, `BR-02`
- **Purpose:** Lists each user's workout programs and the activities included in those programs ordered by execution sequence (`order_no`). Verifies that the same activity can appear multiple times at different positions within a program (`Program 1`: `1: Running`, `2: Push-up`, `3: Running`).
- **SQL Structure:** 4-table nested `INNER JOIN`, `ORDER BY`.

```sql
SELECT
    u.user_id,
    u.first_name & ' ' & u.last_name AS full_name,
    wp.program_id,
    wp.program_name,
    pa.order_no,
    a.activity_name
FROM ((users AS u
    INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id)
    INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id)
    INNER JOIN activities AS a ON pa.activity_id = a.activity_id
ORDER BY u.user_id, wp.program_id, pa.order_no;
```

- **Verified Result on Seed Data (9 rows):**

| `user_id` | `full_name` | `program_id` | `program_name` | `order_no` | `activity_name` |
|---|---|---:|---|---:|---|
| `10000000001` | Alice Johnson | 1 | Morning Cardio Boost | 1 | Running |
| `10000000001` | Alice Johnson | 1 | Morning Cardio Boost | 2 | Push-up |
| `10000000001` | Alice Johnson | 1 | Morning Cardio Boost | 3 | Running |
| `10000000001` | Alice Johnson | 2 | Core and Mobility Plan | 1 | Plank |
| `10000000001` | Alice Johnson | 2 | Core and Mobility Plan | 2 | Squat |
| `10000000002` | Liam Carter | 3 | Full Body Strength | 1 | Push-up |
| `10000000002` | Liam Carter | 3 | Full Body Strength | 2 | Squat |
| `10000000003` | Maya Patel | 4 | Endurance Cycling Plan | 1 | Cycling |
| `10000000004` | Noah Brooks | 5 | Low-Impact Recovery | 1 | Swimming |

---

### QS-02 — Per-User Workout Performance Summary (November 2026)
- **Saved Query Name:** `04_select_02_user_workout_summary`
- **Related Requirements / Rules:** `FR-05`, `FR-07`, `BR-03`, `BR-04`
- **Purpose:** Calculates the total session count, total exercise duration, average intensity (`intensity_rpe`), and maximum heart rate for users who performed at least one workout between `#2026-11-01#` and `#2026-11-30#`.
- **SQL Structure:** 4-table nested `INNER JOIN`, composite FK join `(program_id, order_no)`, `BETWEEN #...# AND #...#`, `GROUP BY`, `COUNT`, `SUM`, `AVG`, `MAX`, `ORDER BY`.

```sql
SELECT
    u.user_id,
    u.first_name & ' ' & u.last_name AS full_name,
    COUNT(ad.activity_detail_id) AS total_sessions,
    SUM(ad.duration_minutes) AS total_duration_min,
    ROUND(AVG(ad.intensity_rpe), 2) AS avg_intensity_rpe,
    MAX(ad.heart_rate) AS max_heart_rate
FROM ((users AS u
    INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id)
    INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id)
    INNER JOIN activity_details AS ad ON (pa.program_id = ad.program_id AND pa.order_no = ad.order_no)
WHERE ad.activity_date BETWEEN #2026-11-01# AND #2026-11-30#
GROUP BY u.user_id, u.first_name, u.last_name
ORDER BY SUM(ad.duration_minutes) DESC;
```

- **Verified Result on Seed Data (3 rows):**

| `user_id` | `full_name` | `total_sessions` | `total_duration_min` | `avg_intensity_rpe` | `max_heart_rate` |
|---|---|---:|---:|---:|---:|
| `10000000001` | Alice Johnson | 4 | 90 | 6.5 | 158 |
| `10000000003` | Maya Patel | 1 | 45 | 7 | 148 |
| `10000000002` | Liam Carter | 2 | 45 | 8.5 | 144 |

---

### QS-03 — High Daily Calorie Intake Report (`>= 1000` kcal)
- **Saved Query Name:** `04_select_03_daily_calorie_intake`
- **Related Requirements / Rules:** `FR-06`, `FR-07`, `BR-05`
- **Purpose:** Calculates each user's meal count and total calorie intake per day, listing days with a daily total of `1000` kcal or more sorted from highest to lowest.
- **SQL Structure:** `INNER JOIN`, `GROUP BY`, `COUNT`, `SUM`, `HAVING`, `ORDER BY`.

```sql
SELECT
    u.user_id,
    u.first_name & ' ' & u.last_name AS full_name,
    m.meal_date,
    COUNT(m.meal_id) AS meal_count,
    SUM(m.calories) AS total_calories
FROM users AS u
    INNER JOIN meals AS m ON u.user_id = m.user_id
GROUP BY u.user_id, u.first_name, u.last_name, m.meal_date
HAVING SUM(m.calories) >= 1000
ORDER BY SUM(m.calories) DESC;
```

- **Verified Result on Seed Data (2 rows):**

| `user_id` | `full_name` | `meal_date` | `meal_count` | `total_calories` |
|---|---|---|---:|---:|
| `10000000001` | Alice Johnson | `2026-11-03` | 3 | 1310 |
| `10000000002` | Liam Carter | `2026-11-04` | 2 | 1300 |

---

### QS-04 — Unlogged Program Steps
- **Saved Query Name:** `04_select_04_unlogged_program_steps`
- **Related Requirements / Rules:** `FR-04`, `FR-05`, `BR-02`, `BR-03`
- **Purpose:** Identifies program steps defined in workout programs that do not yet have any execution log (`activity_details`).
- **SQL Structure:** 5 tables, outer `LEFT JOIN` on the composite key and `WHERE ... IS NULL` filter.

```sql
SELECT
    u.user_id,
    u.first_name & ' ' & u.last_name AS full_name,
    wp.program_id,
    wp.program_name,
    pa.order_no,
    a.activity_name
FROM (((users AS u
    INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id)
    INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id)
    INNER JOIN activities AS a ON pa.activity_id = a.activity_id)
    LEFT JOIN activity_details AS ad ON (pa.program_id = ad.program_id AND pa.order_no = ad.order_no)
WHERE ad.activity_detail_id IS NULL
ORDER BY wp.program_id, pa.order_no;
```

- **Verified Result on Seed Data (3 rows):**

| `user_id` | `full_name` | `program_id` | `program_name` | `order_no` | `activity_name` |
|---|---|---:|---|---:|---|
| `10000000001` | Alice Johnson | 1 | Morning Cardio Boost | 3 | Running |
| `10000000001` | Alice Johnson | 2 | Core and Mobility Plan | 2 | Squat |
| `10000000004` | Noah Brooks | 5 | Low-Impact Recovery | 1 | Swimming |

---

## 2. `UPDATE` Scenarios (`sql/queries/update_queries.sql`)

### QS-05 — Update User Address
- **Saved Query Name:** `05_update_01_user_address`
- **Related Requirements / Rules:** `FR-01`, `FR-07`
- **Purpose:** Updates the street address of `user_id = '10000000001'` (Alice Johnson).
- **Verification Result:** `1` row affected (`120 Oak Street, Austin, TX` → `250 Congress Ave, Austin, TX`).

```sql
UPDATE users
SET address = '250 Congress Ave, Austin, TX'
WHERE user_id = '10000000001';
```

---

### QS-06 — Extend Workout Program End Date
- **Saved Query Name:** `05_update_02_extend_program_end_date`
- **Related Requirements / Rules:** `FR-02`, `FR-07`, `BR-06`
- **Purpose:** Extends the end date of `program_id = 1` (`Morning Cardio Boost`) from `#2026-11-30#` to `#2026-12-15#`.
- **Validation Rule Compliance:** Satisfies the `workout_programs` table-level `Validation Rule` (`[end_date] >= [start_date]`) (`#2026-12-15# >= #2026-11-01#`).
- **Verification Result:** `1` row affected.

```sql
UPDATE workout_programs
SET end_date = #2026-12-15#
WHERE program_id = 1;
```

---

### QS-07 — Correct Performed Activity Metrics
- **Saved Query Name:** `05_update_03_activity_detail_metrics`
- **Related Requirements / Rules:** `FR-05`, `FR-07`, `BR-06`
- **Purpose:** Corrects the duration, intensity, and heart rate values for `activity_detail_id = 2` (Program 1, Order 2 — Push-up).
- **Validation Rule Compliance:** `duration_minutes > 0` (`20`), `intensity_rpe Between 1 And 10` (`7`), `heart_rate > 0 And <= 250` (`132`).
- **Verification Result:** `1` row affected.

```sql
UPDATE activity_details
SET duration_minutes = 20,
    intensity_rpe = 7,
    heart_rate = 132
WHERE activity_detail_id = 2;
```

---

## 3. `DELETE` Scenarios (`sql/queries/delete_queries.sql`)

All delete queries below fully comply with the `ON DELETE RESTRICT` rule. Even after executing all three queries sequentially on the seed data, at least **5 records** remain in every table.

### QS-08 — Delete Erroneous Nutrition Record
- **Saved Query Name:** `06_delete_01_meal_record`
- **Related Requirements / Rules:** `FR-06`, `FR-07`, `BR-05`
- **Purpose:** Deletes `meal_id = 3` (Alice Johnson — Snack, 210 kcal). Because no child table references `meals`, the deletion succeeds directly.
- **Verification Result:** `1` row deleted (`meals`: `6 → 5` rows).

```sql
DELETE FROM meals
WHERE meal_id = 3;
```

---

### QS-09 — Delete Performed Workout Record
- **Saved Query Name:** `06_delete_02_activity_detail_record`
- **Related Requirements / Rules:** `FR-05`, `FR-07`
- **Purpose:** Deletes the workout record `activity_detail_id = 4` (Alice Johnson — Program 2 Order 1, Plank). Because `activity_details` is a leaf table, the deletion succeeds directly.
- **Verification Result:** `1` row deleted (`activity_details`: `7 → 6` rows).

```sql
DELETE FROM activity_details
WHERE activity_detail_id = 4;
```

---

### QS-10 — Delete Unlogged Program Step by Composite PK
- **Saved Query Name:** `06_delete_03_unused_program_activity`
- **Related Requirements / Rules:** `FR-04`, `FR-07`, `BR-02`
- **Purpose:** Deletes the record with `program_id = 2` and `order_no = 2` (`Core and Mobility Plan` — Step 2: Squat) using its composite primary key condition. Because no child records exist in `activity_details` for this step, it is deleted without violating `ON DELETE RESTRICT`.
- **Verification Result:** `1` row deleted (`program_activities`: `9 → 8` rows).

```sql
DELETE FROM program_activities
WHERE program_id = 2 AND order_no = 2;
```

### Table Row Counts After Delete Scenarios

| Table | Initial Row Count | After `QS-08`..`QS-10` |
|---|---:|---:|
| `users` | 5 | 5 |
| `activities` | 6 | 6 |
| `workout_programs` | 5 | 5 |
| `meals` | 6 | 5 |
| `program_activities` | 9 | 8 |
| `activity_details` | 7 | 6 |

---

## 4. `ON DELETE RESTRICT` Referential Integrity Verification Test (Negative Scenario)

Because **`ON DELETE RESTRICT`** is intentionally enforced on all foreign key relationships in the schema ([04-data-dictionary.md](./04-data-dictionary.md) Section 3), the database engine blocks direct deletion of a parent row that still has related child records.

**Test Query:**

```sql
DELETE FROM workout_programs
WHERE program_id = 1;
```

- **Expected and Verified MS Access Behavior:** Because 3 steps in `program_activities` reference `program_id = 1`, MS Access rejects the operation and raises the following referential integrity error:
  > `The record cannot be deleted or changed because table 'program_activities' includes related records.`
- **Saved Query Policy:** Because this statement is intentionally designed to trigger an error as a verification test, it is not included in `sql/queries/delete_queries.sql` or in the MS Access `QueryDefs` list.
- **Intentional Cascading Delete Order:** When a workout program with related records must be deleted, the application layer obtains user confirmation and deletes from child to parent in the order `activity_details` → `program_activities` → `workout_programs`.
