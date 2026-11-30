"""Fitness Tracking System - Flask web UI over the MS Access (.accdb) database."""
import os
from datetime import date, datetime
from numbers import Number
from pathlib import Path

from flask import Flask, render_template, request, send_from_directory, url_for

from . import db

REPO_ROOT = Path(__file__).resolve().parents[2]

GENDER_TR = {"Male": "Erkek", "Female": "Kadın", "Other": "Diğer"}
MEAL_TR = {"Breakfast": "Kahvaltı", "Lunch": "Öğle", "Dinner": "Akşam", "Snack": "Ara öğün", "Other": "Diğer"}


def create_app():
    app = Flask(__name__)
    app.config["DB_PATH"] = os.environ.get(
        "FTS_DB_PATH", str(REPO_ROOT / "database" / "fitness-tracking-system.accdb")
    )
    app.config["SQL_DIR"] = REPO_ROOT / "sql"
    app.config["SECRET_KEY"] = os.environ.get("FTS_SECRET_KEY") or os.urandom(24)

    app.teardown_appcontext(db.close_db)

    @app.template_filter("d")
    def fmt_date(value):
        return value.strftime("%d.%m.%Y") if isinstance(value, (date, datetime)) else (value or "")

    @app.template_filter("iso")
    def iso_date(value):
        return value.strftime("%Y-%m-%d") if isinstance(value, (date, datetime)) else (value or "")

    @app.template_filter("gender")
    def gender_tr(value):
        return GENDER_TR.get(value, value)

    @app.template_filter("meal")
    def meal_tr(value):
        return MEAL_TR.get(value, value)

    @app.template_filter("num")
    def fmt_num(value, decimals=2):
        if not isinstance(value, Number) or isinstance(value, bool):
            return value
        if value == int(value):
            return str(int(value))
        return f"{value:.{decimals}f}"

    @app.route("/favicon.ico")
    def favicon():
        return send_from_directory(
            app.static_folder, "favicon.svg", mimetype="image/svg+xml"
        )

    def page_url(endpoint, page):
        args = request.args.to_dict()
        args["page"] = page
        return url_for(endpoint, **args)

    @app.context_processor
    def inject_globals():
        return {"GENDER_TR": GENDER_TR, "MEAL_TR": MEAL_TR, "today": date.today(), "page_url": page_url}

    @app.errorhandler(db.DataError)
    def data_error(exc):
        return render_template("error.html", message=str(exc)), 500

    @app.errorhandler(404)
    def not_found(_exc):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(_exc):
        return render_template("500.html"), 500

    from .views import activities, dashboard, logs, meals, programs, reports, users

    for module in (dashboard, users, activities, programs, logs, meals, reports):
        app.register_blueprint(module.bp)

    return app
