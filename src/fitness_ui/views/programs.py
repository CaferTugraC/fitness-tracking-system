from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..db import execute, last_identity, query, scalar
from ..validation import clean_program, clean_step
from . import paginate, run_write, user_options

bp = Blueprint("programs", __name__, url_prefix="/programs")


def get_program(program_id):
    program = query(
        "SELECT wp.*, u.first_name & ' ' & u.last_name AS full_name "
        "FROM workout_programs AS wp INNER JOIN users AS u ON wp.user_id = u.user_id "
        "WHERE wp.program_id = ?",
        (program_id,),
        one=True,
    )
    if not program:
        abort(404)
    return program


@bp.route("/")
def list_programs():
    user_id = request.args.get("user_id") or ""
    sql = """
        SELECT wp.*, u.first_name & ' ' & u.last_name AS full_name,
            (SELECT COUNT(*) FROM program_activities AS pa WHERE pa.program_id = wp.program_id) AS step_count,
            (SELECT COUNT(*) FROM activity_details AS ad WHERE ad.program_id = wp.program_id) AS log_count
        FROM workout_programs AS wp INNER JOIN users AS u ON wp.user_id = u.user_id
    """
    params = ()
    if user_id:
        sql += " WHERE wp.user_id = ?"
        params = (user_id,)
    sql += " ORDER BY wp.start_date DESC, wp.program_id DESC"
    programs, pagination = paginate(query(sql, params), request.args.get("page", type=int, default=1))
    return render_template(
        "programs/list.html", programs=programs, pagination=pagination, users=user_options(), user_id=user_id
    )


@bp.route("/new", methods=["GET", "POST"])
def new_program():
    values, errors = {"user_id": request.args.get("user_id", "")}, {}
    if request.method == "POST":
        values, errors = clean_program(request.form)
        created = {}

        def insert():
            execute(
                "INSERT INTO workout_programs (user_id, program_name, start_date, end_date) VALUES (?, ?, ?, ?)",
                (values["user_id"], values["program_name"], values["start_date"], values["end_date"]),
            )
            created["id"] = last_identity()

        if not errors and run_write(insert, "Program oluşturuldu. Şimdi adımlarını ekleyebilirsiniz."):
            return redirect(url_for("programs.detail", program_id=created["id"]))
    return render_template("programs/form.html", program=values, errors=errors, users=user_options(), new=True)


@bp.route("/<int:program_id>")
def detail(program_id):
    program = get_program(program_id)
    steps = query(
        """
        SELECT pa.order_no, pa.activity_id, a.activity_name,
            (SELECT COUNT(*) FROM activity_details AS ad
             WHERE ad.program_id = pa.program_id AND ad.order_no = pa.order_no) AS log_count
        FROM program_activities AS pa INNER JOIN activities AS a ON pa.activity_id = a.activity_id
        WHERE pa.program_id = ? ORDER BY pa.order_no
        """,
        (program_id,),
    )
    logs = query(
        """
        SELECT ad.*, a.activity_name
        FROM (activity_details AS ad
            INNER JOIN program_activities AS pa
                ON (ad.program_id = pa.program_id AND ad.order_no = pa.order_no))
            INNER JOIN activities AS a ON pa.activity_id = a.activity_id
        WHERE ad.program_id = ? ORDER BY ad.activity_date DESC, ad.activity_detail_id DESC
        """,
        (program_id,),
    )
    next_order = (scalar("SELECT MAX(order_no) FROM program_activities WHERE program_id = ?", (program_id,)) or 0) + 1
    return render_template(
        "programs/detail.html",
        program=program,
        steps=steps,
        logs=logs,
        activities=query("SELECT * FROM activities ORDER BY activity_name"),
        next_order=next_order,
        edit_step=request.args.get("edit_step", type=int),
    )


@bp.route("/<int:program_id>/edit", methods=["GET", "POST"])
def edit_program(program_id):
    program = get_program(program_id)
    errors = {}
    if request.method == "POST":
        values, errors = clean_program(request.form)
        if not errors:
            out_of_range = scalar(
                "SELECT COUNT(*) FROM activity_details WHERE program_id = ? "
                "AND (activity_date < ? OR activity_date > ?)",
                (program_id, values["start_date"], values["end_date"]),
            )
            if out_of_range:
                errors["end_date"] = (
                    f"{out_of_range} egzersiz kaydı yeni tarih aralığının dışında kalıyor."
                )
        program.update(values)
        if not errors and run_write(
            lambda: execute(
                "UPDATE workout_programs SET user_id = ?, program_name = ?, start_date = ?, end_date = ? "
                "WHERE program_id = ?",
                (values["user_id"], values["program_name"], values["start_date"], values["end_date"], program_id),
            ),
            "Program güncellendi.",
        ):
            return redirect(url_for("programs.detail", program_id=program_id))
    return render_template("programs/form.html", program=program, errors=errors, users=user_options(), new=False)


@bp.route("/<int:program_id>/delete", methods=["GET", "POST"])
def delete_program(program_id):
    program = get_program(program_id)
    if request.method == "POST":
        def cascade():
            execute("DELETE FROM activity_details WHERE program_id = ?", (program_id,))
            execute("DELETE FROM program_activities WHERE program_id = ?", (program_id,))
            execute("DELETE FROM workout_programs WHERE program_id = ?", (program_id,))

        if run_write(cascade, f"'{program['program_name']}' programı silindi."):
            return redirect(url_for("users.detail", user_id=program["user_id"]))
        return redirect(url_for("programs.detail", program_id=program_id))
    impact = [
        ("Egzersiz kaydı", scalar("SELECT COUNT(*) FROM activity_details WHERE program_id = ?", (program_id,))),
        ("Program adımı", scalar("SELECT COUNT(*) FROM program_activities WHERE program_id = ?", (program_id,))),
    ]
    return render_template(
        "confirm_delete.html",
        title=f"'{program['program_name']}' programı silinsin mi?",
        impact=impact,
        cancel_url=url_for("programs.detail", program_id=program_id),
    )


# --- Program steps (program_activities, composite PK) -------------------------

@bp.route("/<int:program_id>/steps", methods=["POST"])
def add_step(program_id):
    get_program(program_id)
    values, errors = clean_step(request.form)
    if errors:
        for msg in errors.values():
            flash(msg, "error")
    else:
        run_write(
            lambda: execute(
                "INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (?, ?, ?)",
                (program_id, values["order_no"], values["activity_id"]),
            ),
            f"{values['order_no']}. adım eklendi.",
        )
    return redirect(url_for("programs.detail", program_id=program_id))


def _step_log_count(program_id, order_no):
    return scalar(
        "SELECT COUNT(*) FROM activity_details WHERE program_id = ? AND order_no = ?", (program_id, order_no)
    )


@bp.route("/<int:program_id>/steps/<int:order_no>/edit", methods=["POST"])
def edit_step(program_id, order_no):
    if _step_log_count(program_id, order_no):
        flash("Kaydı olan bir adımın aktivitesi değiştirilemez; geçmiş kayıtlar bozulur.", "error")
    else:
        activity_id = request.form.get("activity_id", type=int)
        run_write(
            lambda: execute(
                "UPDATE program_activities SET activity_id = ? WHERE program_id = ? AND order_no = ?",
                (activity_id, program_id, order_no),
            ),
            f"{order_no}. adım güncellendi.",
        )
    return redirect(url_for("programs.detail", program_id=program_id))


@bp.route("/<int:program_id>/steps/<int:order_no>/delete", methods=["POST"])
def delete_step(program_id, order_no):
    logs = _step_log_count(program_id, order_no)
    if logs:
        flash(f"Bu adımın {logs} egzersiz kaydı var; önce kayıtları silin (ON DELETE RESTRICT).", "error")
    else:
        run_write(
            lambda: execute(
                "DELETE FROM program_activities WHERE program_id = ? AND order_no = ?", (program_id, order_no)
            ),
            f"{order_no}. adım silindi.",
        )
    return redirect(url_for("programs.detail", program_id=program_id))
