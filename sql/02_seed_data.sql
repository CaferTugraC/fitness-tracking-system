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
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. users (5 rows)
-- -----------------------------------------------------------------------------
INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000001', 'Alice', 'Johnson', '120 Oak Street, Austin, TX', 28, 'Female');

INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000002', 'Liam', 'Carter', '45 Maple Avenue, Seattle, WA', 34, 'Male');

INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000003', 'Maya', 'Patel', '88 Pine Road, Boston, MA', 25, 'Female');

INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000004', 'Noah', 'Brooks', '310 Cedar Lane, Denver, CO', 41, 'Male');

INSERT INTO users (user_id, first_name, last_name, address, age, gender)
VALUES ('10000000005', 'Sofia', 'Rivera', '72 Birch Blvd, Chicago, IL', 30, 'Female');

-- -----------------------------------------------------------------------------
-- 2. activities (6 rows)
-- -----------------------------------------------------------------------------
INSERT INTO activities (activity_id, activity_name) VALUES (1, 'Running');
INSERT INTO activities (activity_id, activity_name) VALUES (2, 'Push-up');
INSERT INTO activities (activity_id, activity_name) VALUES (3, 'Squat');
INSERT INTO activities (activity_id, activity_name) VALUES (4, 'Plank');
INSERT INTO activities (activity_id, activity_name) VALUES (5, 'Cycling');
INSERT INTO activities (activity_id, activity_name) VALUES (6, 'Swimming');

-- -----------------------------------------------------------------------------
-- 3. workout_programs (5 rows)
-- -----------------------------------------------------------------------------
INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (1, '10000000001', 'Morning Cardio Boost', #2026-11-01#, #2026-11-30#);

INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (2, '10000000001', 'Core and Mobility Plan', #2026-11-10#, #2026-12-10#);

INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (3, '10000000002', 'Full Body Strength', #2026-11-01#, #2026-12-15#);

INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (4, '10000000003', 'Endurance Cycling Plan', #2026-11-05#, #2026-12-05#);

INSERT INTO workout_programs (program_id, user_id, program_name, start_date, end_date)
VALUES (5, '10000000004', 'Low-Impact Recovery', #2026-11-15#, #2026-12-15#);

-- -----------------------------------------------------------------------------
-- 4. meals (6 rows)
-- -----------------------------------------------------------------------------
INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (1, '10000000001', 'Breakfast', 420, #2026-11-03#);

INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (2, '10000000001', 'Lunch', 680, #2026-11-03#);

INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (3, '10000000001', 'Snack', 210, #2026-11-03#);

INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (4, '10000000002', 'Breakfast', 510, #2026-11-04#);

INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (5, '10000000002', 'Dinner', 790, #2026-11-04#);

INSERT INTO meals (meal_id, user_id, meal_type, calories, meal_date)
VALUES (6, '10000000003', 'Lunch', 640, #2026-11-08#);

-- -----------------------------------------------------------------------------
-- 5. program_activities (9 rows)
-- -----------------------------------------------------------------------------
-- Program 1 (Alice - Morning Cardio Boost: Running -> Push-up -> Running)
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (1, 1, 1);
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (1, 2, 2);
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (1, 3, 1);

-- Program 2 (Alice - Core and Mobility Plan: Plank -> Squat)
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (2, 1, 4);
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (2, 2, 3);

-- Program 3 (Liam - Full Body Strength: Push-up -> Squat)
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (3, 1, 2);
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (3, 2, 3);

-- Program 4 (Maya - Endurance Cycling Plan: Cycling)
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (4, 1, 5);

-- Program 5 (Noah - Low-Impact Recovery: Swimming)
INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (5, 1, 6);

-- -----------------------------------------------------------------------------
-- 6. activity_details (7 rows)
-- -----------------------------------------------------------------------------
INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (1, 1, 1, #2026-11-03#, 30, 7, 152);

INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (2, 1, 2, #2026-11-03#, 15, 6, 128);

INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (3, 1, 1, #2026-11-05#, 35, 8, 158);

INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (4, 2, 1, #2026-11-12#, 10, 5, 112);

INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (5, 3, 1, #2026-11-04#, 20, 8, 136);

INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (6, 3, 2, #2026-11-04#, 25, 9, 144);

INSERT INTO activity_details (activity_detail_id, program_id, order_no, activity_date, duration_minutes, intensity_rpe, heart_rate)
VALUES (7, 4, 1, #2026-11-08#, 45, 7, 148);
