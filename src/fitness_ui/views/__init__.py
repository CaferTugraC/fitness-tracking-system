"""Shared helpers for the view blueprints."""
from flask import flash

from ..db import DataError, query, transaction


def user_options():
    return query(
        "SELECT user_id, first_name & ' ' & last_name AS full_name "
        "FROM users ORDER BY first_name, last_name"
    )


def paginate(items, page=1, per_page=20):
    total = len(items)
    pages = max(1, (total + per_page - 1) // per_page)
    page = max(1, min(page or 1, pages))
    start = (page - 1) * per_page
    return items[start : start + per_page], {"page": page, "pages": pages, "total": total}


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
