-- =============================================================================
-- 01_create_tables.sql
-- Fitness Tracking System - Microsoft Access (ACE/Jet SQL)
-- =============================================================================
-- Creates all 6 normalized (3NF / BCNF) tables in parent-to-child dependency
-- order with PRIMARY KEY, UNIQUE, NOT NULL, and FOREIGN KEY (default RESTRICT)
-- constraints.
--
-- MS Access SQL View Note:
-- Execute each CREATE TABLE statement one at a time without "--" comment lines.
-- Range/domain validation rules (e.g., RPE 1-10, calories > 0) are documented
-- in docs/tr/04-veri-sozlugu.md for MS Access Validation Rules & app validation.
-- =============================================================================

-- 1. users (Manual 11-digit string PK to avoid 32-bit LONG overflow)
CREATE TABLE users (
    user_id TEXT(20) NOT NULL,
    first_name TEXT(50) NOT NULL,
    last_name TEXT(50) NOT NULL,
    address TEXT(255) NOT NULL,
    age INTEGER NOT NULL,
    gender TEXT(20) NOT NULL,
    CONSTRAINT pk_users PRIMARY KEY (user_id)
);

-- 2. activities (Reusable activity catalog)
CREATE TABLE activities (
    activity_id AUTOINCREMENT NOT NULL,
    activity_name TEXT(100) NOT NULL,
    CONSTRAINT pk_activities PRIMARY KEY (activity_id),
    CONSTRAINT uq_activities_name UNIQUE (activity_name)
);

-- 3. workout_programs (Personal workout programs assigned to a single user)
CREATE TABLE workout_programs (
    program_id AUTOINCREMENT NOT NULL,
    user_id TEXT(20) NOT NULL,
    program_name TEXT(100) NOT NULL,
    start_date DATETIME NOT NULL,
    end_date DATETIME NOT NULL,
    CONSTRAINT pk_workout_programs PRIMARY KEY (program_id),
    CONSTRAINT fk_workout_programs_user FOREIGN KEY (user_id)
        REFERENCES users (user_id)
);

-- 4. meals (Daily meal and calorie intake records per user)
CREATE TABLE meals (
    meal_id AUTOINCREMENT NOT NULL,
    user_id TEXT(20) NOT NULL,
    meal_type TEXT(30) NOT NULL,
    calories INTEGER NOT NULL,
    meal_date DATETIME NOT NULL,
    CONSTRAINT pk_meals PRIMARY KEY (meal_id),
    CONSTRAINT fk_meals_user FOREIGN KEY (user_id)
        REFERENCES users (user_id)
);

-- 5. program_activities (Weak entity: ordered activity list per workout program)
CREATE TABLE program_activities (
    program_id LONG NOT NULL,
    order_no INTEGER NOT NULL,
    activity_id LONG NOT NULL,
    CONSTRAINT pk_program_activities PRIMARY KEY (program_id, order_no),
    CONSTRAINT fk_program_activities_program FOREIGN KEY (program_id)
        REFERENCES workout_programs (program_id),
    CONSTRAINT fk_program_activities_activity FOREIGN KEY (activity_id)
        REFERENCES activities (activity_id)
);

-- 6. activity_details (Execution records linked strictly to program_activities)
CREATE TABLE activity_details (
    activity_detail_id AUTOINCREMENT NOT NULL,
    program_id LONG NOT NULL,
    order_no INTEGER NOT NULL,
    activity_date DATETIME NOT NULL,
    duration_minutes INTEGER NOT NULL,
    intensity_rpe INTEGER NOT NULL,
    heart_rate INTEGER NOT NULL,
    CONSTRAINT pk_activity_details PRIMARY KEY (activity_detail_id),
    CONSTRAINT fk_activity_details_program_activity FOREIGN KEY (program_id, order_no)
        REFERENCES program_activities (program_id, order_no)
);
