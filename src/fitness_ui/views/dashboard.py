from flask import Blueprint, render_template

from ..db import query, scalar

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def index():
    counts = {
        "users": scalar("SELECT COUNT(*) FROM users"),
        "programs": scalar("SELECT COUNT(*) FROM workout_programs"),
        "activities": scalar("SELECT COUNT(*) FROM activities"),
        "logs": scalar("SELECT COUNT(*) FROM activity_details"),
        "meals": scalar("SELECT COUNT(*) FROM meals"),
    }
    workload = query(
        """
        SELECT TOP 10 u.user_id, u.first_name & ' ' & u.last_name AS full_name,
               COUNT(ad.activity_detail_id) AS sessions,
               SUM(ad.duration_minutes) AS minutes,
               AVG(ad.intensity_rpe) AS avg_rpe
        FROM ((users AS u
            INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id)
            INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id)
            INNER JOIN activity_details AS ad
                ON (pa.program_id = ad.program_id AND pa.order_no = ad.order_no)
        GROUP BY u.user_id, u.first_name, u.last_name
        ORDER BY SUM(ad.duration_minutes) DESC
        """
    )
    calories = query(
        """
        SELECT TOP 10 u.user_id, u.first_name & ' ' & u.last_name AS full_name,
               SUM(m.calories) AS total, COUNT(m.meal_id) AS meal_count
        FROM users AS u INNER JOIN meals AS m ON u.user_id = m.user_id
        GROUP BY u.user_id, u.first_name, u.last_name
        ORDER BY SUM(m.calories) DESC
        """
    )
    recent = query(
        """
        SELECT TOP 6 ad.activity_detail_id, ad.activity_date, ad.duration_minutes,
               ad.intensity_rpe, ad.heart_rate, a.activity_name, wp.program_id,
               wp.program_name, u.first_name & ' ' & u.last_name AS full_name
        FROM (((activity_details AS ad
            INNER JOIN program_activities AS pa
                ON (ad.program_id = pa.program_id AND ad.order_no = pa.order_no))
            INNER JOIN activities AS a ON pa.activity_id = a.activity_id)
            INNER JOIN workout_programs AS wp ON pa.program_id = wp.program_id)
            INNER JOIN users AS u ON wp.user_id = u.user_id
        ORDER BY ad.activity_date DESC, ad.activity_detail_id DESC
        """
    )
    return render_template(
        "dashboard.html",
        counts=counts,
        workload=workload,
        max_minutes=max((r["minutes"] or 0 for r in workload), default=0),
        calories=calories,
        max_calories=max((r["total"] or 0 for r in calories), default=0),
        recent=recent,
    )
