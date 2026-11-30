"""Shared helpers for the view blueprints."""
from flask import flash

from ..db import DataError, query, transaction


def user_options():
    return query(
        "SELECT user_id, first_name & ' ' & last_name AS full_name "
        "FROM users ORDER BY first_name, last_name"
    )


def run_write(fn, success_message):
    """Run ``fn`` inside a transaction; flash the outcome. Returns True on success."""
    try:
        with transaction():
            fn()
    except DataError as exc:
        flash(str(exc), "error")
        return False
    flash(success_message, "success")
    return True
