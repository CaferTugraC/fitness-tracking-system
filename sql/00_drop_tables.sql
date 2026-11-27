-- =============================================================================
-- 00_drop_tables.sql
-- Fitness Tracking System - Microsoft Access (ACE/Jet SQL)
-- =============================================================================
-- Drops all tables in reverse foreign-key dependency order so the schema can be
-- rebuilt cleanly from scratch.
--
-- MS Access SQL View Note:
-- Execute each statement one at a time without the "--" comment lines.
-- =============================================================================

-- 1. Drop activity_details (references program_activities)
DROP TABLE activity_details;

-- 2. Drop program_activities (references workout_programs, activities)
DROP TABLE program_activities;

-- 3. Drop meals (references users)
DROP TABLE meals;

-- 4. Drop workout_programs (references users)
DROP TABLE workout_programs;

-- 5. Drop activities (catalog table)
DROP TABLE activities;

-- 6. Drop users (root entity table)
DROP TABLE users;
