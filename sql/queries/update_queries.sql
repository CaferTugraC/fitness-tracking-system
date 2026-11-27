-- =============================================================================
-- update_queries.sql
-- Fitness Tracking System - Microsoft Access (ACE/Jet SQL)
-- =============================================================================
-- Query Scenarios: QS-05 through QS-07 (UPDATE)
-- All updates satisfy the 10 MS Access Validation Rules defined in build_db.ps1.
--
-- MS Access SQL View Note:
-- Execute each UPDATE statement one at a time without "--" comment lines.
-- Lines starting with "-- @query:" define saved query names for scripts/build_db.ps1.
-- =============================================================================

-- QS-05: Update a user's street address (FR-01)
-- @query: 05_update_01_user_address
UPDATE users
SET address = '250 Congress Ave, Austin, TX'
WHERE user_id = '10000000001';

-- QS-06: Extend a workout program's end date (FR-02, BR-06: end_date >= start_date)
-- @query: 05_update_02_extend_program_end_date
UPDATE workout_programs
SET end_date = #2026-12-15#
WHERE program_id = 1;

-- QS-07: Correct duration, intensity (RPE), and heart rate on a logged activity (FR-05, BR-06)
-- @query: 05_update_03_activity_detail_metrics
UPDATE activity_details
SET duration_minutes = 20,
    intensity_rpe = 7,
    heart_rate = 132
WHERE activity_detail_id = 2;
