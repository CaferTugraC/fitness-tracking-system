-- =============================================================================
-- 00_drop_tables.sql
-- Fitness Tracking System - Microsoft Access (ACE/Jet SQL)
-- =============================================================================
-- Drops all tables in reverse foreign-key dependency order so the schema can be
-- rebuilt cleanly from scratch.
--
-- MS Access SQL View Note:
-- Execute each statement one at a time without the "--" comment lines.
-- Lines starting with "-- @query:" define saved query names for scripts/build_db.ps1.
-- =============================================================================

-- @query: 00_drop_01_activity_details
DROP TABLE activity_details;

-- @query: 00_drop_02_program_activities
DROP TABLE program_activities;

-- @query: 00_drop_03_meals
DROP TABLE meals;

-- @query: 00_drop_04_workout_programs
DROP TABLE workout_programs;

-- @query: 00_drop_05_activities
DROP TABLE activities;

-- @query: 00_drop_06_users
DROP TABLE users;
