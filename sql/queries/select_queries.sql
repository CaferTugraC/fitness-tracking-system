-- =============================================================================
-- select_queries.sql
-- Fitness Tracking System - Microsoft Access (ACE/Jet SQL)
-- =============================================================================
-- Query Scenarios: QS-01 through QS-04 (SELECT)
--
-- MS Access SQL View Note:
-- Execute each SELECT statement one at a time without "--" comment lines.
-- Lines starting with "-- @query:" define saved query names for scripts/build_db.ps1.
-- =============================================================================

-- QS-01: Users' workout programs and ordered activity schedules (4-table JOIN)
-- @query: 04_select_01_program_schedule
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

-- QS-02: Per-user completed workout summary in November 2026 (composite FK JOIN + GROUP BY)
-- @query: 04_select_02_user_workout_summary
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

-- QS-03: Daily calorie intake totals of 1000 kcal or more (GROUP BY + HAVING)
-- @query: 04_select_03_daily_calorie_intake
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

-- QS-04: Planned program activity steps with no logged execution yet (LEFT JOIN + IS NULL)
-- @query: 04_select_04_unlogged_program_steps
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
