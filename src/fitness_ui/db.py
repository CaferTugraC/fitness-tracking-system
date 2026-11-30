"""MS Access (.accdb) data access via the 64-bit Access ODBC driver.

One connection per request (stored on flask.g); writes go through
``transaction()`` so multi-step deletes are atomic.
"""
import struct
from contextlib import contextmanager
from pathlib import Path

import pyodbc
from flask import current_app, g

ACE_DOWNLOAD = "https://www.microsoft.com/en-us/download/details.aspx?id=54920"


class DataError(Exception):
    """User-facing database error (already translated to a readable message)."""


def python_bits():
    return struct.calcsize("P") * 8


def find_access_driver():
    """Return the installed ODBC driver that can open .accdb files, or None.

    Matched by the ``*.accdb`` pattern instead of the exact English name, because
    the driver name is localized on some Office installations.
    """
    return next((d for d in pyodbc.drivers() if "*.accdb" in d.lower()), None)


def diagnose(path):
    """Return a list of human-readable problems that prevent connecting (empty if none)."""
    problems = []
    if not Path(path).is_file():
        problems.append(
            f"Veritabanı dosyası bulunamadı: {path}\n"
            "Çözüm: depo kökünde `powershell -ExecutionPolicy Bypass -File .\\scripts\\build_db.ps1 "
            "-Mode Rebuild -CleanQueries` komutunu çalıştırın."
        )
    if not find_access_driver():
        bits = python_bits()
        other = 32 if bits == 64 else 64
        problems.append(
            f"Bu {bits}-bit Python için .accdb açabilen bir Access ODBC sürücüsü yüklü değil.\n"
            f"Muhtemel neden: bilgisayarda Office/Access yok ya da {other}-bit kurulu.\n"
            f"Çözüm: {bits}-bit Microsoft Access Database Engine 2016'yı kurun ({ACE_DOWNLOAD}); "
            f"Office {other}-bit ise kurulumu `accessdatabaseengine_X64.exe /quiet` ile başlatın. "
            f"Alternatif: Office ile aynı bit sürümünde ({other}-bit) Python kullanın.\n"
            f"Yüklü ODBC sürücüleri: {', '.join(pyodbc.drivers()) or '(yok)'}"
        )
    return problems


def connect(path):
    problems = diagnose(path)
    if problems:
        raise DataError("\n\n".join(problems))
    try:
        return pyodbc.connect(f"DRIVER={{{find_access_driver()}}};DBQ={path};", autocommit=False)
    except pyodbc.Error as exc:
        hint = ""
        if Path(str(path)[:-6] + ".laccdb").exists():
            hint = "\nDosya şu an MS Access'te açık görünüyor; Access'i kapatıp tekrar deneyin."
        raise DataError(f"Veritabanına bağlanılamadı: {path}\nSürücü hatası: {exc}{hint}") from exc


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DB_PATH"])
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
