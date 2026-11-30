from datetime import date

from flask import Blueprint, abort, redirect, render_template, request, url_for

from ..db import execute, query
from ..validation import MEAL_TYPES, clean_meal
from . import paginate, run_write, user_options

bp = Blueprint("meals", __name__, url_prefix="/meals")


@bp.route("/", methods=["GET", "POST"])
def list_meals():
    user_id = request.args.get("user_id") or ""
    values = {"user_id": user_id, "meal_date": date.today(), "meal_type": "Breakfast"}
    errors = {}
    if request.method == "POST":
        values, errors = clean_meal(request.form)
        if not errors and run_write(
            lambda: execute(
                "INSERT INTO meals (user_id, meal_type, calories, meal_date) VALUES (?, ?, ?, ?)",
                (values["user_id"], values["meal_type"], values["calories"], values["meal_date"]),
            ),
            "Öğün kaydedildi.",
        ):
            return redirect(url_for("meals.list_meals", user_id=values["user_id"] if user_id else None))
    sql = (
        "SELECT m.*, u.first_name & ' ' & u.last_name AS full_name "
        "FROM meals AS m INNER JOIN users AS u ON m.user_id = u.user_id"
    )
    params = ()
    if user_id:
        sql += " WHERE m.user_id = ?"
        params = (user_id,)
    sql += " ORDER BY m.meal_date DESC, m.meal_id DESC"
    all_meals = query(sql, params)

    daily = {}
    for m in all_meals:
        key = (m["meal_date"], m["user_id"])
        daily[key] = daily.get(key, 0) + m["calories"]
    meals, pagination = paginate(all_meals, request.args.get("page", type=int, default=1))
    return render_template(
        "meals/list.html",
        meals=meals,
        pagination=pagination,
        total_calories=sum(m["calories"] for m in all_meals),
        users=user_options(),
        user_id=user_id,
        values=values,
        errors=errors,
        meal_types=MEAL_TYPES,
        daily=daily,
    )


@bp.route("/<int:meal_id>/edit", methods=["GET", "POST"])
def edit_meal(meal_id):
    meal = query("SELECT * FROM meals WHERE meal_id = ?", (meal_id,), one=True)
    if not meal:
        abort(404)
    errors = {}
    if request.method == "POST":
        values, errors = clean_meal(request.form)
        meal.update(values)
        if not errors and run_write(
            lambda: execute(
                "UPDATE meals SET user_id = ?, meal_type = ?, calories = ?, meal_date = ? WHERE meal_id = ?",
                (values["user_id"], values["meal_type"], values["calories"], values["meal_date"], meal_id),
            ),
            "Öğün güncellendi.",
        ):
            return redirect(url_for("meals.list_meals"))
    return render_template(
        "meals/form.html", meal=meal, errors=errors, users=user_options(), meal_types=MEAL_TYPES
    )


@bp.route("/<int:meal_id>/delete", methods=["POST"])
def delete_meal(meal_id):
    run_write(lambda: execute("DELETE FROM meals WHERE meal_id = ?", (meal_id,)), "Öğün silindi.")
    return redirect(request.form.get("next") or url_for("meals.list_meals"))
