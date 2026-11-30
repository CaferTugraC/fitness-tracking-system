from flask import Blueprint, abort, redirect, render_template, request, url_for

from ..db import execute, query
from ..validation import GENDERS, clean_user
from . import paginate, run_write

bp = Blueprint("users", __name__, url_prefix="/users")


def _get_user(user_id):
    user = query("SELECT * FROM users WHERE user_id = ?", (user_id,), one=True)
    if not user:
        abort(404)
    return user


@bp.route("/")
def list_users():
    q = (request.args.get("q") or "").strip()
    sql = """
        SELECT u.*,
            (SELECT COUNT(*) FROM workout_programs AS wp WHERE wp.user_id = u.user_id) AS program_count,
            (SELECT COUNT(*) FROM meals AS m WHERE m.user_id = u.user_id) AS meal_count
        FROM users AS u
    """
    params = ()
    if q:
        sql += " WHERE u.first_name & ' ' & u.last_name LIKE ? OR u.user_id LIKE ?"
        params = (f"%{q}%", f"%{q}%")
    sql += " ORDER BY u.first_name, u.last_name"
    users, pagination = paginate(query(sql, params), request.args.get("page", type=int, default=1))
    return render_template("users/list.html", users=users, pagination=pagination, q=q)


@bp.route("/new", methods=["GET", "POST"])
def new_user():
    values, errors = {}, {}
    if request.method == "POST":
        values, errors = clean_user(request.form, new=True)
        if not errors and run_write(
            lambda: execute(
                "INSERT INTO users (user_id, first_name, last_name, address, age, gender) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (values["user_id"], values["first_name"], values["last_name"],
                 values["address"], values["age"], values["gender"]),
            ),
            "Kullanıcı eklendi.",
        ):
            return redirect(url_for("users.detail", user_id=values["user_id"]))
    return render_template("users/form.html", user=values, errors=errors, genders=GENDERS, new=True)


@bp.route("/<user_id>")
def detail(user_id):
    user = _get_user(user_id)
    programs = query(
        """
        SELECT wp.*,
            (SELECT COUNT(*) FROM program_activities AS pa WHERE pa.program_id = wp.program_id) AS step_count,
            (SELECT COUNT(*) FROM activity_details AS ad WHERE ad.program_id = wp.program_id) AS log_count
        FROM workout_programs AS wp WHERE wp.user_id = ? ORDER BY wp.start_date DESC
        """,
        (user_id,),
    )
    meals = query(
        "SELECT * FROM meals WHERE user_id = ? ORDER BY meal_date DESC, meal_id DESC", (user_id,)
    )
    stats = query(
        """
        SELECT COUNT(*) AS sessions, SUM(ad.duration_minutes) AS minutes,
               AVG(ad.intensity_rpe) AS avg_rpe, MAX(ad.heart_rate) AS max_hr
        FROM activity_details AS ad INNER JOIN workout_programs AS wp
            ON ad.program_id = wp.program_id
        WHERE wp.user_id = ?
        """,
        (user_id,),
        one=True,
    )
    return render_template(
        "users/detail.html", user=user, programs=programs, meals=meals, stats=stats,
        total_calories=sum(m["calories"] for m in meals),
    )


@bp.route("/<user_id>/edit", methods=["GET", "POST"])
def edit_user(user_id):
    user = _get_user(user_id)
    errors = {}
    if request.method == "POST":
        values, errors = clean_user(request.form, new=False)
        user.update(values)
        if not errors and run_write(
            lambda: execute(
                "UPDATE users SET first_name = ?, last_name = ?, address = ?, age = ?, gender = ? "
                "WHERE user_id = ?",
                (values["first_name"], values["last_name"], values["address"],
                 values["age"], values["gender"], user_id),
            ),
            "Kullanıcı güncellendi.",
        ):
            return redirect(url_for("users.detail", user_id=user_id))
    return render_template("users/form.html", user=user, errors=errors, genders=GENDERS, new=False)


@bp.route("/<user_id>/delete", methods=["GET", "POST"])
def delete_user(user_id):
    user = _get_user(user_id)
    sub = "SELECT program_id FROM workout_programs WHERE user_id = ?"
    if request.method == "POST":
        # Intentional cascade, child -> parent order (docs/tr/04-veri-sozlugu.md §3).
        def cascade():
            execute(f"DELETE FROM activity_details WHERE program_id IN ({sub})", (user_id,))
            execute(f"DELETE FROM program_activities WHERE program_id IN ({sub})", (user_id,))
            execute("DELETE FROM workout_programs WHERE user_id = ?", (user_id,))
            execute("DELETE FROM meals WHERE user_id = ?", (user_id,))
            execute("DELETE FROM users WHERE user_id = ?", (user_id,))

        if run_write(cascade, f"{user['first_name']} {user['last_name']} ve tüm kayıtları silindi."):
            return redirect(url_for("users.list_users"))
        return redirect(url_for("users.detail", user_id=user_id))

    impact = [
        ("Egzersiz kaydı", query(f"SELECT COUNT(*) AS n FROM activity_details WHERE program_id IN ({sub})", (user_id,), one=True)["n"]),
        ("Program adımı", query(f"SELECT COUNT(*) AS n FROM program_activities WHERE program_id IN ({sub})", (user_id,), one=True)["n"]),
        ("Antrenman programı", query("SELECT COUNT(*) AS n FROM workout_programs WHERE user_id = ?", (user_id,), one=True)["n"]),
        ("Beslenme kaydı", query("SELECT COUNT(*) AS n FROM meals WHERE user_id = ?", (user_id,), one=True)["n"]),
    ]
    return render_template(
        "confirm_delete.html",
        title=f"{user['first_name']} {user['last_name']} silinsin mi?",
        impact=impact,
        cancel_url=url_for("users.detail", user_id=user_id),
    )
