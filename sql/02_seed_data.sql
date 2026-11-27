-- =============================================================================
-- 02_seed_data.sql
-- Fitness Tracking System - Microsoft Access (ACE/Jet SQL)
-- =============================================================================
-- Inserts consistent English sample data in parent-to-child dependency order.
-- Explicit IDs are provided for AUTOINCREMENT columns to keep FK references
-- deterministic during manual execution.
--
-- MS Access SQL View Note:
-- Execute each INSERT statement one at a time without "--" comment lines.
-- Lines starting with "-- @query:" define saved query names for scripts/build_db.ps1.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. users (5 rows)
-- -----------------------------------------------------------------------------
-- @query: 02_seed_01_users_01_alice
INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000001', 'Alice', 'Johnson', '120 Oak Street, Austin, TX', 28, 'Female');

-- @query: 02_seed_01_users_02_liam
INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000002', 'Liam', 'Carter', '45 Maple Avenue, Seattle, WA', 34, 'Male');

-- @query: 02_seed_01_users_03_maya
INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000003', 'Maya', 'Patel', '88 Pine Road, Boston, MA', 25, 'Female');

-- @query: 02_seed_01_users_04_noah
INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000004', 'Noah', 'Brooks', '310 Cedar Lane, Denver, CO', 41, 'Male');

-- @query: 02_seed_01_users_05_sofia
INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000005', 'Sofia', 'Rivera', '72 Birch Blvd, Chicago, IL', 30, 'Female');

-- -----------------------------------------------------------------------------
-- 2. activities (6 rows)
-- -----------------------------------------------------------------------------
-- @query: 02_seed_02_activities_01_running
INSERT INTO activities (activity_id, activity_name) VALUES (1, 'Running');

-- @query: 02_seed_02_activities_02_pushup
INSERT INTO activities (activity_id, activity_name) VALUES (2, 'Push-up');

-- @query: 02_seed_02_activities_03_squat
INSERT INTO activities (activity_id, activity_name) VALUES (3, 'Squat');

-- @query: 02_seed_02_activities_04_plank
INSERT INTO activities (activity_id, activity_name) VALUES (4, 'Plank');

-- @query: 02_seed_02_activities_05_cycling
INSERT INTO activities (activity_id, activity_name) VALUES (5, 'Cycling');

-- @query: 02_seed_02_activities_06_swimming
INSERT INTO activities (activity_id, activity_name) VALUES (6, 'Swimming');

-- -----------------------------------------------------------------------------
-- 3. workout_programs (5 rows)
-- -----------------------------------------------------------------------------
-- @query: 02_seed_03_programs_01_morning_cardio
INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (1, '10000000001', 'Morning Cardio Boost', #2026-11-01#, #2026-11-30#);

-- @query: 02_seed_03_programs_02_core_mobility
INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (2, '10000000001', 'Core and Mobility Plan', #2026-11-10#, #2026-12-10#);

-- @query: 02_seed_03_programs_03_full_body
INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (3, '10000000002', 'Full Body Strength', #2026-11-01#, #2026-12-15#);

-- @query: 02_seed_03_programs_04_cycling
INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (4, '10000000003', 'Endurance Cycling Plan', #2026-11-05#, #2026-12-05#);

-- @query: 02_seed_03_programs_05_recovery
INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (5, '10000000004', 'Low-Impact Recovery', #2026-11-15#, #2026-12-15#);

-- -----------------------------------------------------------------------------
-- 4. meals (6 rows)
-- -----------------------------------------------------------------------------
-- @query: 02_seed_04_meals_01_alice_breakfast
INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (1, '10000000001', 'Breakfast', 420, #2026-11-03#);

-- @query: 02_seed_04_meals_02_alice_lunch
INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (2, '10000000001', 'Lunch', 680, #2026-11-03#);

-- @query: 02_seed_04_meals_03_alice_snack
INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (3, '10000000001', 'Snack', 210, #2026-11-03#);

-- @query: 02_seed_04_meals_04_liam_breakfast
INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (4, '10000000002', 'Breakfast', 510, #2026-11-04#);

-- @query: 02_seed_04_meals_05_liam_dinner
INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (5, '10000000002', 'Dinner', 790, #2026-11-04#);

-- @query: 02_seed_04_meals_06_maya_lunch
INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (6, '10000000003', 'Lunch', 640, #2026-11-08#);

-- -----------------------------------------------------------------------------
-- 5. program_activities (9 rows)
-- -----------------------------------------------------------------------------
-- Program 1 (Alice - Morning Cardio Boost: Running -> Push-up -> Running)
-- @query: 02_seed_05_prog_act_01_p1_o1
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (1, 1, 1);

-- @query: 02_seed_05_prog_act_02_p1_o2
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (1, 2, 2);

-- @query: 02_seed_05_prog_act_03_p1_o3
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (1, 3, 1);

-- Program 2 (Alice - Core and Mobility Plan: Plank -> Squat)
-- @query: 02_seed_05_prog_act_04_p2_o1
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (2, 1, 4);

-- @query: 02_seed_05_prog_act_05_p2_o2
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (2, 2, 3);

-- Program 3 (Liam - Full Body Strength: Push-up -> Squat)
-- @query: 02_seed_05_prog_act_06_p3_o1
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (3, 1, 2);

-- @query: 02_seed_05_prog_act_07_p3_o2
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (3, 2, 3);

-- Program 4 (Maya - Endurance Cycling Plan: Cycling)
-- @query: 02_seed_05_prog_act_08_p4_o1
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (4, 1, 5);

-- Program 5 (Noah - Low-Impact Recovery: Swimming)
-- @query: 02_seed_05_prog_act_09_p5_o1
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (5, 1, 6);

-- -----------------------------------------------------------------------------
-- 6. activity_details (7 rows)
-- -----------------------------------------------------------------------------
-- @query: 02_seed_06_act_details_01_p1_o1
INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (1, 1, 1, #2026-11-03#, 30, 7, 152);

-- @query: 02_seed_06_act_details_02_p1_o2
INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (2, 1, 2, #2026-11-03#, 15, 6, 128);

-- @query: 02_seed_06_act_details_03_p1_o1
INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (3, 1, 1, #2026-11-05#, 35, 8, 158);

-- @query: 02_seed_06_act_details_04_p2_o1
INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (4, 2, 1, #2026-11-12#, 10, 5, 112);

-- @query: 02_seed_06_act_details_05_p3_o1
INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (5, 3, 1, #2026-11-04#, 20, 8, 136);

-- @query: 02_seed_06_act_details_06_p3_o2
INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (6, 3, 2, #2026-11-04#, 25, 9, 144);

-- @query: 02_seed_06_act_details_07_p4_o1
INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (7, 4, 1, #2026-11-08#, 45, 7, 148);
