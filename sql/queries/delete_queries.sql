-- =============================================================================
-- delete_queries.sql
-- Fitness Tracking System - Microsoft Access (ACE/Jet SQL)
-- =============================================================================
-- Query Scenarios: QS-08 through QS-10 (DELETE)
-- All deletions comply with ON DELETE RESTRICT and leave at least 5 rows in
-- every table when executed sequentially against the initial seed data.
--
-- MS Access SQL View Note:
-- Execute each DELETE statement one at a time without "--" comment lines.
-- Lines starting with "-- @query:" define saved query names for scripts/build_db.ps1.
-- =============================================================================

-- QS-08: Delete an erroneously entered snack meal record (meals: 6 -> 5 rows)
-- @query: 06_delete_01_meal_record
DELETE FROM meals
WHERE meal_id = 3;

-- QS-09: Delete a specific completed activity log entry (activity_details: 7 -> 6 rows)
-- @query: 06_delete_02_activity_detail_record
DELETE FROM activity_details
WHERE activity_detail_id = 4;

-- QS-10: Delete an unexecuted program activity step by composite PK (program_activities: 9 -> 8 rows)
-- @query: 06_delete_03_unused_program_activity
DELETE FROM program_activities
WHERE program_id = 2 AND order_no = 2;
