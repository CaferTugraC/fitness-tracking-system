from numbers import Number

from flask import Blueprint, abort, current_app, render_template

from ..db import query
from ..reports import load_reports

bp = Blueprint("reports", __name__, url_prefix="/reports")

COLUMN_LABELS = {
    "user_id": "Kimlik No", "full_name": "Ad Soyad", "program_id": "Program", "program_name": "Program Adı",
    "order_no": "Sıra", "activity_name": "Aktivite", "total_sessions": "Seans",
    "total_duration_min": "Toplam Süre (dk)", "avg_intensity_rpe": "Ort. RPE", "max_heart_rate": "Maks. Nabız",
    "meal_date": "Tarih", "meal_count": "Öğün Sayısı", "total_calories": "Toplam kcal",
}


def _reports():
    return load_reports(current_app.config["SQL_DIR"] / "queries" / "select_queries.sql")


@bp.route("/")
@bp.route("/<report_id>")
def show(report_id=None):
    reports = _reports()
    if not reports:
        abort(404)
    current = next((r for r in reports if r["id"] == report_id), None) if report_id else reports[0]
    if current is None:
        abort(404)
    rows = query(current["sql"])
    columns = list(rows[0].keys()) if rows else []
    numeric_cols = {
        c
        for c in columns
        if any(isinstance(r[c], Number) and not isinstance(r[c], bool) for r in rows)
    }
    return render_template(
        "reports.html",
        reports=reports,
        current=current,
        rows=rows,
        columns=columns,
        numeric_cols=numeric_cols,
        labels=COLUMN_LABELS,
    )
