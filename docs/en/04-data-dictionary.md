<!-- Source: docs/tr/04-veri-sozlugu.md, synced at: 3e4186a -->

# Data Dictionary

This document defines all tables, columns, data types, keys, and validation rules of the Fitness Tracking System at both the logical and physical (**Microsoft Access `.accdb`**) layers.

---

## 1. Naming Convention and ER → SQL Mapping Standard

All database objects are defined in English **`snake_case`**; MS Access/SQL reserved words (`User`, `Name`, `Date`) are avoided.

| ER Entity (Turkish) | ER Entity (`er-diagram-en.png`) | SQL Table Name | Primary Key (PK) | PK Generation Strategy |
|---|---|---|---|---|
| `Kullanıcı` | `User` | `users` | `user_id` | Manual (`TEXT(20)`) |
| `Antrenman Programı` | `Workout Program` | `workout_programs` | `program_id` | `AUTOINCREMENT` |
| `Yemek Öğünü` | `Meal` | `meals` | `meal_id` | `AUTOINCREMENT` |
| `Aktivite` | `Activity` | `activities` | `activity_id` | `AUTOINCREMENT` |
| `Program Aktivitesi` | `Program Activity` | `program_activities` | `(program_id, order_no)` | Composite PK (`LONG`, `INTEGER`) |
| `Aktivite Detayı` | `Activity Detail` | `activity_details` | `activity_detail_id` | `AUTOINCREMENT` |

---

## 2. Table and Column Definitions

### 2.1 `users` (`User` / `Kullanıcı`)

| Column Name | MS Access Type | Constraints | Description & Validation Rule |
|---|---|---|---|
| `user_id` | `TEXT(20)` | `PK`, `NOT NULL` | User's unique 11-digit ID number (e.g., `'10000000001'`). `TEXT(20)` is chosen to prevent 32-bit `LONG` overflow. |
| `first_name` | `TEXT(50)` | `NOT NULL` | User's first name (`first_name` instead of the reserved word `Name`). |
| `last_name` | `TEXT(50)` | `NOT NULL` | User's last name. |
| `address` | `TEXT(255)` | `NOT NULL` | User's street address. |
| `age` | `INTEGER` | `NOT NULL` | User's age (`age > 0 AND age <= 120`). |
| `gender` | `TEXT(20)` | `NOT NULL` | Gender (`'Male'`, `'Female'`, `'Other'`). |

---

### 2.2 `workout_programs` (`Workout Program` / `Antrenman Programı`)

| Column Name | MS Access Type | Constraints | Description & Validation Rule |
|---|---|---|---|
| `program_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Unique identifier of the workout program. |
| `user_id` | `TEXT(20)` | `FK → users(user_id)`, `NOT NULL` | User to whom the program is assigned. |
| `program_name` | `TEXT(100)` | `NOT NULL` | Name of the workout program. |
| `start_date` | `DATETIME` | `NOT NULL` | Program start date. |
| `end_date` | `DATETIME` | `NOT NULL` | Program end date (`end_date >= start_date`). |

---

### 2.3 `activities` (`Activity` / `Aktivite`)

| Column Name | MS Access Type | Constraints | Description & Validation Rule |
|---|---|---|---|
| `activity_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Unique identifier of the activity in the catalog. |
| `activity_name` | `TEXT(100)` | `NOT NULL`, `UNIQUE` | Unique name of the activity/exercise (e.g., `'Running'`, `'Push-up'`). |

---

### 2.4 `program_activities` (`Program Activity` / `Program Aktivitesi` — Weak Entity)

| Column Name | MS Access Type | Constraints | Description & Validation Rule |
|---|---|---|---|
| `program_id` | `LONG` | `PK`, `FK → workout_programs(program_id)`, `NOT NULL` | Parent workout program (32-bit integer matching `AUTOINCREMENT`). |
| `order_no` | `INTEGER` | `PK`, `NOT NULL` | Sequence number of the activity within the program (`order_no >= 1`). |
| `activity_id` | `LONG` | `FK → activities(activity_id)`, `NOT NULL` | Catalog activity to be performed at this step. |

---

### 2.5 `activity_details` (`Activity Detail` / `Aktivite Detayı`)

| Column Name | MS Access Type | Constraints | Description & Validation Rule |
|---|---|---|---|
| `activity_detail_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Unique identifier of the performed activity log entry. |
| `program_id` | `LONG` | `FK (composite) → program_activities(program_id, order_no)`, `NOT NULL` | Program to which the performed activity belongs. |
| `order_no` | `INTEGER` | `FK (composite) → program_activities(program_id, order_no)`, `NOT NULL` | Sequence number of the performed activity within the program. |
| `activity_date` | `DATETIME` | `NOT NULL` | Date on which the activity was performed (`start_date <= activity_date <= end_date`; `activity_date` instead of the reserved function `Date`). |
| `duration_minutes` | `INTEGER` | `NOT NULL` | Exercise duration in minutes (`duration_minutes > 0`). |
| `intensity_rpe` | `INTEGER` | `NOT NULL` | Rating of Perceived Exertion / intensity scale — RPE (`1 <= intensity_rpe <= 10`). |
| `heart_rate` | `INTEGER` | `NOT NULL` | Heart rate in beats per minute (bpm) (`heart_rate > 0 AND heart_rate <= 250`). |

---

### 2.6 `meals` (`Meal` / `Yemek Öğünü`)

| Column Name | MS Access Type | Constraints | Description & Validation Rule |
|---|---|---|---|
| `meal_id` | `AUTOINCREMENT` | `PK`, `NOT NULL` | Unique identifier of the nutrition record. |
| `user_id` | `TEXT(20)` | `FK → users(user_id)`, `NOT NULL` | User to whom the record belongs. |
| `meal_type` | `TEXT(30)` | `NOT NULL` | Meal category (`'Breakfast'`, `'Lunch'`, `'Dinner'`, `'Snack'`, `'Other'`). |
| `calories` | `INTEGER` | `NOT NULL` | Calorie intake in kcal (`calories > 0`). |
| `meal_date` | `DATETIME` | `NOT NULL` | Date of the nutrition record (`meal_date` instead of the reserved function `Date`). |

---

## 3. Delete Policy and Referential Integrity

**`ON DELETE RESTRICT`** (MS Access's default referential integrity behavior) is intentionally enforced on all foreign key relationships:

| Relationship (Child Table → Parent Table) | Delete Policy | Rationale |
|---|---|---|
| `workout_programs.user_id → users.user_id` | `RESTRICT` | Prevents accidental deletion of a user with active programs and loss of related data. |
| `meals.user_id → users.user_id` | `RESTRICT` | Prevents accidental deletion of a user with existing nutrition history. |
| `program_activities.program_id → workout_programs.program_id` | `RESTRICT` | Prevents unintended deletion of program steps and their associated workout logs. |
| `program_activities.activity_id → activities.activity_id` | `RESTRICT` | Prevents deleting an activity from the catalog that is referenced by programs and breaking historical records. |
| `activity_details.(program_id, order_no) → program_activities.(program_id, order_no)` | `RESTRICT` | Prevents direct deletion of a program step that has execution history. |

> **Intentional Cascading Delete:** When a user or workout program is intentionally deleted, the application layer obtains explicit user confirmation and performs ordered deletion from child tables up to parent tables (`activity_details` → `program_activities` → `workout_programs` / `meals` → `users`).

---

## 4. Constraint Enforcement Layers (MS Access Platform Limits)

Due to the technical limitations of the Microsoft Access (ACE/Jet SQL) engine, constraints are distributed across the following layers:

| Constraint Type | Examples | Enforcement Layer |
|---|---|---|
| **Structural Constraints (`PK`, `FK`, `UNIQUE`, `NOT NULL`, `RESTRICT`)** | All primary/foreign keys, composite FK, unique `activity_name` | `sql/01_create_tables.sql` (Database DDL) |
| **Single-Column / Row-Level Field Constraints** | `intensity_rpe BETWEEN 1 AND 10`, `duration_minutes > 0`, `calories > 0`, `meal_type IN (...)`, `end_date >= start_date` | Access Table Validation Rule + Application Layer *(standard MS Access SQL View does not support `CHECK` inside `CREATE TABLE`)* |
| **Multi-Table Business Rules & Authorization** | Ensuring `activity_details.activity_date` falls within the related program's `start_date`–`end_date` range; ensuring the signed-in user only logs entries for their own `program_id` | Application Layer *(standard MS Access SQL does not support `CREATE TRIGGER`)* |

---

## 5. MS Access Design View Validation Rules

After executing `sql/01_create_tables.sql`, the following expressions can be entered manually in MS Access Table Design View or applied automatically using `scripts/build_db.ps1 -Mode ApplyRules` (or `-Mode Rebuild`):

| Table | Target (Field / Table) | Access *Validation Rule* | Recommended *Validation Text* |
|---|---|---|---|
| `users` | Field: `user_id` | `Like "###########"` | `User ID must be exactly 11 digits.` |
| `users` | Field: `age` | `> 0 And <= 120` | `Age must be between 1 and 120.` |
| `users` | Field: `gender` | `In ("Male","Female","Other")` | `Gender must be Male, Female, or Other.` |
| `workout_programs` | **Table Properties** | `[end_date] >= [start_date]` | `End date must be on or after start date.` |
| `program_activities` | Field: `order_no` | `>= 1` | `Order number must be at least 1.` |
| `activity_details` | Field: `duration_minutes` | `> 0` | `Duration must be greater than 0 minutes.` |
| `activity_details` | Field: `intensity_rpe` | `Between 1 And 10` | `Intensity (RPE) must be between 1 and 10.` |
| `activity_details` | Field: `heart_rate` | `> 0 And <= 250` | `Heart rate must be between 1 and 250 bpm.` |
| `meals` | Field: `meal_type` | `In ("Breakfast","Lunch","Dinner","Snack","Other")` | `Meal type must be Breakfast, Lunch, Dinner, Snack, or Other.` |
| `meals` | Field: `calories` | `> 0` | `Calories must be greater than 0.` |

> **MS Access Note:** The `[end_date] >= [start_date]` rule compares two different columns and must therefore be placed in **Table Properties → Validation Rule** (*Property Sheet*) rather than at the field level.
