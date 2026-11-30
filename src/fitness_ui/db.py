"""MS Access (.accdb) data access via the 64-bit Access ODBC driver.

One connection per request (stored on flask.g); writes go through
``transaction()`` so multi-step deletes are atomic.
"""
from contextlib import contextmanager

import pyodbc
from flask import current_app, g

ACCESS_DRIVER = "{Microsoft Access Driver (*.mdb, *.accdb)}"


class DataError(Exception):
    """User-facing database error (already translated to a readable message)."""


def get_db():
    if "db" not in g:
        path = current_app.config["DB_PATH"]
        try:
            g.db = pyodbc.connect(f"DRIVER={ACCESS_DRIVER};DBQ={path};", autocommit=False)
        except pyodbc.Error as exc:
            raise DataError(
                f"Veritabanına bağlanılamadı: {path}. "
                "Dosyanın var olduğundan ve MS Access'te açık olmadığından emin olun."
            ) from exc
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=(), one=False):
    cur = get_db().cursor()
    cur.execute(sql, params)
    cols = [c[0] for c in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    if one:
        return rows[0] if rows else None
    return rows


def scalar(sql, params=()):
    row = get_db().cursor().execute(sql, params).fetchone()
    return row[0] if row else None


def execute(sql, params=()):
    cur = get_db().cursor()
    try:
        cur.execute(sql, params)
    except pyodbc.Error as exc:
        raise DataError(translate_error(exc)) from exc
    return cur.rowcount


def last_identity():
    return scalar("SELECT @@IDENTITY")


@contextmanager
def transaction():
    db = get_db()
    try:
        yield
        db.commit()
    except Exception:
        db.rollback()
        raise


def translate_error(exc):
    msg = str(exc)
    low = msg.lower()
    if "duplicate" in low or "yinelenen" in low or "3022" in low:
        return "Bu anahtar değeriyle bir kayıt zaten var."
    if "related record" in low or "ilişkili kayıt" in low or "3200" in low or "3201" in low:
        return "İlişkili kayıtlar olduğu için işlem yapılamadı (ON DELETE RESTRICT)."
    if "validation" in low or "doğrulama" in low:
        return "Değer, veritabanı doğrulama kuralına uymuyor."
    return f"Veritabanı hatası: {msg}"
