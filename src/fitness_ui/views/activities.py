from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..db import execute, query
from ..validation import clean_activity
from . import paginate, run_write

bp = Blueprint("activities", __name__, url_prefix="/activities")


@bp.route("/", methods=["GET", "POST"])
def list_activities():
    errors, values = {}, {}
    if request.method == "POST":
        values, errors = clean_activity(request.form)
        if not errors and run_write(
            lambda: execute("INSERT INTO activities (activity_name) VALUES (?)", (values["activity_name"],)),
            f"'{values['activity_name']}' kataloğa eklendi.",
        ):
            return redirect(url_for("activities.list_activities"))
    activities, pagination = paginate(
        query(
            """
            SELECT a.activity_id, a.activity_name,
                (SELECT COUNT(*) FROM program_activities AS pa WHERE pa.activity_id = a.activity_id) AS usage_count
            FROM activities AS a ORDER BY a.activity_name
            """
        ),
        request.args.get("page", type=int, default=1),
    )
    edit_id = request.args.get("edit", type=int)
    return render_template(
        "activities.html",
        activities=activities,
        pagination=pagination,
        errors=errors,
        values=values,
        edit_id=edit_id,
    )


@bp.route("/<int:activity_id>/rename", methods=["POST"])
def rename(activity_id):
    values, errors = clean_activity(request.form)
    if errors:
        flash(errors["activity_name"], "error")
        return redirect(url_for("activities.list_activities", edit=activity_id))
    run_write(
        lambda: execute("UPDATE activities SET activity_name = ? WHERE activity_id = ?",
                        (values["activity_name"], activity_id)),
        "Aktivite adı güncellendi.",
    )
    return redirect(url_for("activities.list_activities"))


@bp.route("/<int:activity_id>/delete", methods=["POST"])
def delete(activity_id):
    used = query("SELECT COUNT(*) AS n FROM program_activities WHERE activity_id = ?", (activity_id,), one=True)["n"]
    if used:
        flash(f"Bu aktivite {used} program adımında kullanılıyor; silinemez (ON DELETE RESTRICT).", "error")
    else:
        run_write(lambda: execute("DELETE FROM activities WHERE activity_id = ?", (activity_id,)), "Aktivite silindi.")
    return redirect(url_for("activities.list_activities"))
