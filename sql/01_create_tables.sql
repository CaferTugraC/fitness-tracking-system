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
-- Lines starting with "-- @query:" define saved query names for scripts/build_db.ps1.
-- =============================================================================

-- @query: 01_create_01_users
CREATE TABLE users (
    user_id TEXT(20) NOT NULL,
    first_name TEXT(50) NOT NULL,
    last_name TEXT(50) NOT NULL,
    address TEXT(255) NOT NULL,
    age INTEGER NOT NULL,
    gender TEXT(20) NOT NULL,
    CONSTRAINT pk_users PRIMARY KEY (user_id)
);

-- @query: 01_create_02_activities
CREATE TABLE activities (
    activity_id AUTOINCREMENT NOT NULL,
    activity_name TEXT(100) NOT NULL,
    CONSTRAINT pk_activities PRIMARY KEY (activity_id),
    CONSTRAINT uq_activities_name UNIQUE (activity_name)
);

-- @query: 01_create_03_workout_programs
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

-- @query: 01_create_04_meals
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

-- @query: 01_create_05_program_activities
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

-- @query: 01_create_06_activity_details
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
