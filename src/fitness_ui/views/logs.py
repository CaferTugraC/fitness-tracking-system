"""Executed workout logs (activity_details) - FR-05, BR-03, BR-04, BR-06."""
from flask import Blueprint, abort, redirect, render_template, request, url_for

from ..db import execute, query
from ..validation import clean_log
from . import paginate, run_write, user_options

bp = Blueprint("logs", __name__, url_prefix="/logs")

LOG_SELECT = """
    SELECT ad.*, a.activity_name, wp.program_name, wp.user_id,
           u.first_name & ' ' & u.last_name AS full_name
    FROM (((activity_details AS ad
        INNER JOIN program_activities AS pa
            ON (ad.program_id = pa.program_id AND ad.order_no = pa.order_no))
        INNER JOIN activities AS a ON pa.activity_id = a.activity_id)
        INNER JOIN workout_programs AS wp ON pa.program_id = wp.program_id)
        INNER JOIN users AS u ON wp.user_id = u.user_id
"""


def _program_catalog():
    """Programs with their steps, for the dependent program -> step pickers."""
    programs = query(
        "SELECT wp.program_id, wp.program_name, wp.start_date, wp.end_date, wp.user_id, "
        "u.first_name & ' ' & u.last_name AS full_name "
        "FROM workout_programs AS wp INNER JOIN users AS u ON wp.user_id = u.user_id "
        "ORDER BY u.first_name, wp.program_name"
    )
    steps = query(
        "SELECT pa.program_id, pa.order_no, a.activity_name FROM program_activities AS pa "
        "INNER JOIN activities AS a ON pa.activity_id = a.activity_id ORDER BY pa.program_id, pa.order_no"
    )
    by_program = {}
    for s in steps:
        by_program.setdefault(s["program_id"], []).append(
            {"order_no": s["order_no"], "name": s["activity_name"]}
        )
    return [
        {
            "id": p["program_id"],
            "user_id": p["user_id"],
            "label": f"{p['full_name']} — {p['program_name']}",
            "start": p["start_date"].strftime("%Y-%m-%d"),
            "end": p["end_date"].strftime("%Y-%m-%d"),
            "steps": by_program.get(p["program_id"], []),
        }
        for p in programs
    ]


def _program_row(program_id):
    return query("SELECT * FROM workout_programs WHERE program_id = ?", (program_id,), one=True)


@bp.route("/")
def list_logs():
    user_id = request.args.get("user_id") or ""
    sql, params = LOG_SELECT, ()
    if user_id:
        sql += " WHERE wp.user_id = ?"
        params = (user_id,)
    sql += " ORDER BY ad.activity_date DESC, ad.activity_detail_id DESC"
    logs, pagination = paginate(query(sql, params), request.args.get("page", type=int, default=1))
    return render_template(
        "logs/list.html", logs=logs, pagination=pagination, users=user_options(), user_id=user_id
    )


@bp.route("/new", methods=["GET", "POST"])
def new_log():
    user_id = request.values.get("user_id") or ""
    catalog = _program_catalog()
    values = {
        "program_id": request.args.get("program_id", type=int),
        "order_no": request.args.get("order_no", type=int),
    }
    if request.method == "GET" and user_id and not values["program_id"]:
        match = next((p for p in catalog if p["user_id"] == user_id), None)
        if match:
            values["program_id"] = match["id"]
    errors = {}
    if request.method == "POST":
        program_id = request.form.get("program_id", type=int)
        order_no = request.form.get("order_no", type=int)
        program = _program_row(program_id) if program_id else None
        values, errors = clean_log(request.form, program)
        values.update(program_id=program_id, order_no=order_no)
        if not program:
            errors["program_id"] = "Program seçin."
        elif not query(
            "SELECT 1 AS x FROM program_activities WHERE program_id = ? AND order_no = ?",
            (program_id, order_no), one=True,
        ):
            # BR-03: only steps defined in the program can be logged.
            errors["order_no"] = "Bu programda böyle bir adım yok."
        if not errors and run_write(
            lambda: execute(
                "INSERT INTO activity_details (program_id, order_no, activity_date, duration_minutes, "
                "intensity_rpe, heart_rate) VALUES (?, ?, ?, ?, ?, ?)",
                (program_id, order_no, values["activity_date"], values["duration_minutes"],
                 values["intensity_rpe"], values["heart_rate"]),
            ),
            "Egzersiz kaydı eklendi.",
        ):
            if request.form.get("back") == "program":
                return redirect(url_for("programs.detail", program_id=program_id))
            return redirect(url_for("logs.list_logs", user_id=user_id or None))
    return render_template(
        "logs/form.html", log=values, errors=errors, catalog=catalog, new=True,
        back=request.values.get("back", ""), user_id=user_id,
    )


@bp.route("/<int:log_id>/edit", methods=["GET", "POST"])
def edit_log(log_id):
    log = query(LOG_SELECT + " WHERE ad.activity_detail_id = ?", (log_id,), one=True)
    if not log:
        abort(404)
    errors = {}
    if request.method == "POST":
        values, errors = clean_log(request.form, _program_row(log["program_id"]))
        log.update(values)
        if not errors and run_write(
            lambda: execute(
                "UPDATE activity_details SET activity_date = ?, duration_minutes = ?, intensity_rpe = ?, "
                "heart_rate = ? WHERE activity_detail_id = ?",
                (values["activity_date"], values["duration_minutes"], values["intensity_rpe"],
                 values["heart_rate"], log_id),
            ),
            "Egzersiz kaydı güncellendi.",
        ):
            return redirect(url_for("programs.detail", program_id=log["program_id"]))
    return render_template("logs/form.html", log=log, errors=errors, catalog=_program_catalog(), new=False, back="")


@bp.route("/<int:log_id>/delete", methods=["POST"])
def delete_log(log_id):
    run_write(
        lambda: execute("DELETE FROM activity_details WHERE activity_detail_id = ?", (log_id,)),
        "Egzersiz kaydı silindi.",
    )
    return redirect(request.form.get("next") or url_for("logs.list_logs"))
