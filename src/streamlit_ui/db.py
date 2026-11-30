"""Access (.accdb) erişim katmanı. Tüm SQL değerleri '?' parametresiyle gönderilir."""
import os
import re
from datetime import datetime, time
from pathlib import Path

import pandas as pd
import pyodbc

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.environ.get("FTS_DB_PATH", str(REPO_ROOT / "database" / "fitness-tracking-system.accdb")))


def _conn_str():
    driver = next(
        (d for d in pyodbc.drivers() if "*.accdb" in d.lower()),
        "Microsoft Access Driver (*.mdb, *.accdb)",
    )
    return f"DRIVER={{{driver}}};DBQ={DB_PATH};"

GENDERS = ("Male", "Female", "Other")
MEAL_TYPES = ("Breakfast", "Lunch", "Dinner", "Snack", "Other")


class DBError(Exception):
    """Kullanıcıya gösterilecek Türkçe hata mesajı."""


def _dt(d):
    return d if isinstance(d, datetime) else datetime.combine(d, time.min)


def _close(cur, conn):
    for obj in (cur, conn):
        try:
            if obj is not None:
                obj.close()
        except Exception:
            pass


def query(sql, params=()):
    conn = cur = None
    try:
        conn = pyodbc.connect(_conn_str())
        cur = conn.cursor()
        cur.execute(sql, params)
        cols = [c[0] for c in cur.description]
        return pd.DataFrame.from_records([tuple(r) for r in cur.fetchall()], columns=cols)
    except pyodbc.Error as e:
        raise DBError(f"Veritabanı hatası: {e}") from e
    finally:
        _close(cur, conn)


def execute(sql, params=(), integrity_msg="Kısıt ihlali: işlem yapılamadı."):
    conn = cur = None
    try:
        conn = pyodbc.connect(_conn_str(), autocommit=False)
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.rowcount
    except pyodbc.IntegrityError as e:
        if conn:
            conn.rollback()
        raise DBError(integrity_msg) from e
    except pyodbc.Error as e:
        if conn:
            conn.rollback()
        raise DBError(f"Veritabanı hatası: {e}") from e
    finally:
        _close(cur, conn)


# ---------------------------------------------------------------- Kullanıcılar
def users_df():
    return query("SELECT user_id, first_name, last_name, address, age, gender "
                 "FROM users ORDER BY last_name, first_name")


def add_user(user_id, first, last, address, age, gender):
    if not re.fullmatch(r"\d{11}", user_id):
        raise DBError("Kullanıcı numarası tam 11 rakamdan oluşmalıdır.")
    if not first or not last:
        raise DBError("Ad ve soyad boş olamaz.")
    if not 1 <= age <= 120:
        raise DBError("Yaş 1 ile 120 arasında olmalıdır.")
    if gender not in GENDERS:
        raise DBError("Geçersiz cinsiyet.")
    execute("INSERT INTO users (user_id, first_name, last_name, address, age, gender) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, first, last, address, age, gender),
            "Bu kullanıcı numarası zaten kayıtlı.")


def update_user(user_id, first, last, address, age, gender):
    if not first or not last:
        raise DBError("Ad ve soyad boş olamaz.")
    if not 1 <= age <= 120:
        raise DBError("Yaş 1 ile 120 arasında olmalıdır.")
    execute("UPDATE users SET first_name = ?, last_name = ?, address = ?, age = ?, gender = ? "
            "WHERE user_id = ?", (first, last, address, age, gender, user_id))


def delete_user(user_id):
    execute("DELETE FROM users WHERE user_id = ?", (user_id,),
            "Bu kullanıcı silinemez: kullanıcıya ait program veya öğün kayıtları var. "
            "Önce bu kayıtları silmelisiniz.")


# ------------------------------------------------------------------ Aktiviteler
def activities_df():
    return query("SELECT activity_id, activity_name FROM activities ORDER BY activity_name")


def add_activity(name):
    if not name:
        raise DBError("Aktivite adı boş olamaz.")
    execute("INSERT INTO activities (activity_name) VALUES (?)", (name,),
            "Bu aktivite adı zaten mevcut.")


# --------------------------------------------------------------------- Programlar
def programs_df(user_id=None):
    if user_id is None:
        return query("SELECT wp.program_id, wp.user_id, u.first_name, u.last_name, "
                     "wp.program_name, wp.start_date, wp.end_date "
                     "FROM workout_programs AS wp INNER JOIN users AS u ON wp.user_id = u.user_id "
                     "ORDER BY wp.program_id")
    return query("SELECT program_id, user_id, program_name, start_date, end_date "
                 "FROM workout_programs WHERE user_id = ? ORDER BY start_date", (user_id,))


def add_program(user_id, name, start, end):
    if not name:
        raise DBError("Program adı boş olamaz.")
    if end < start:
        raise DBError("Bitiş tarihi başlangıç tarihinden önce olamaz.")
    execute("INSERT INTO workout_programs (user_id, program_name, start_date, end_date) "
            "VALUES (?, ?, ?, ?)", (user_id, name, _dt(start), _dt(end)),
            "Program eklenemedi: kullanıcı bulunamadı veya kısıt ihlali.")


def extend_program(program_id, new_end):
    cur = query("SELECT end_date FROM workout_programs WHERE program_id = ?", (program_id,))
    if cur.empty:
        raise DBError("Program bulunamadı.")
    if _dt(new_end) <= cur.iloc[0, 0]:
        raise DBError("Yeni bitiş tarihi mevcut bitiş tarihinden sonra olmalıdır.")
    execute("UPDATE workout_programs SET end_date = ? WHERE program_id = ?",
            (_dt(new_end), program_id))


def steps_df(program_id):
    return query("SELECT pa.order_no, pa.activity_id, a.activity_name "
                 "FROM program_activities AS pa INNER JOIN activities AS a "
                 "ON pa.activity_id = a.activity_id "
                 "WHERE pa.program_id = ? ORDER BY pa.order_no", (program_id,))


def next_order_no(program_id):
    v = query("SELECT MAX(order_no) AS m FROM program_activities WHERE program_id = ?",
              (program_id,)).iloc[0, 0]
    return 1 if pd.isna(v) else int(v) + 1


def add_step(program_id, order_no, activity_id):
    if order_no < 1:
        raise DBError("Sıra numarası en az 1 olmalıdır.")
    execute("INSERT INTO program_activities (program_id, order_no, activity_id) VALUES (?, ?, ?)",
            (program_id, order_no, activity_id),
            "Bu programda bu sıra numarası zaten kullanılıyor.")


def delete_step(program_id, order_no):
    execute("DELETE FROM program_activities WHERE program_id = ? AND order_no = ?",
            (program_id, order_no),
            "Bu adım egzersiz kayıtlarında kullanıldığı için silinemez.")


# ------------------------------------------------------------- Egzersiz kayıtları
def logs_df():
    return query(
        "SELECT ad.activity_detail_id, u.first_name, u.last_name, wp.program_name, "
        "ad.order_no, a.activity_name, ad.activity_date, ad.duration_minutes, "
        "ad.intensity_rpe, ad.heart_rate "
        "FROM (((activity_details AS ad INNER JOIN workout_programs AS wp "
        "ON ad.program_id = wp.program_id) "
        "INNER JOIN users AS u ON wp.user_id = u.user_id) "
        "INNER JOIN program_activities AS pa "
        "ON (ad.program_id = pa.program_id) AND (ad.order_no = pa.order_no)) "
        "INNER JOIN activities AS a ON pa.activity_id = a.activity_id "
        "ORDER BY ad.activity_date DESC, ad.activity_detail_id DESC")


def _check_metrics(duration, rpe, hr):
    if duration <= 0:
        raise DBError("Süre 0'dan büyük olmalıdır.")
    if not 1 <= rpe <= 10:
        raise DBError("RPE 1 ile 10 arasında olmalıdır.")
    if not 1 <= hr <= 250:
        raise DBError("Kalp atış hızı 1 ile 250 arasında olmalıdır.")


def add_log(program_id, order_no, act_date, duration, rpe, hr):
    _check_metrics(duration, rpe, hr)
    p = query("SELECT start_date, end_date FROM workout_programs WHERE program_id = ?",
              (program_id,))
    if p.empty:
        raise DBError("Program bulunamadı.")
    s, e = p.iloc[0, 0].date(), p.iloc[0, 1].date()
    if not s <= _dt(act_date).date() <= e:
        raise DBError(f"Tarih program aralığında olmalıdır ({s:%d.%m.%Y} - {e:%d.%m.%Y}).")
    execute("INSERT INTO activity_details (program_id, order_no, activity_date, "
            "duration_minutes, intensity_rpe, heart_rate) VALUES (?, ?, ?, ?, ?, ?)",
            (program_id, order_no, _dt(act_date), duration, rpe, hr),
            "Seçilen program adımı bulunamadı veya kısıt ihlali.")


def update_log(detail_id, duration, rpe, hr):
    _check_metrics(duration, rpe, hr)
    execute("UPDATE activity_details SET duration_minutes = ?, intensity_rpe = ?, heart_rate = ? "
            "WHERE activity_detail_id = ?", (duration, rpe, hr, detail_id))


def delete_log(detail_id):
    execute("DELETE FROM activity_details WHERE activity_detail_id = ?", (detail_id,))


# --------------------------------------------------------------------- Beslenme
def meals_df():
    return query("SELECT m.meal_id, u.first_name, u.last_name, m.meal_type, m.calories, m.meal_date "
                 "FROM meals AS m INNER JOIN users AS u ON m.user_id = u.user_id "
                 "ORDER BY m.meal_date DESC, m.meal_id DESC")


def add_meal(user_id, meal_type, calories, meal_date):
    if meal_type not in MEAL_TYPES:
        raise DBError("Geçersiz öğün türü.")
    if calories <= 0:
        raise DBError("Kalori 0'dan büyük olmalıdır.")
    execute("INSERT INTO meals (user_id, meal_type, calories, meal_date) VALUES (?, ?, ?, ?)",
            (user_id, meal_type, calories, _dt(meal_date)),
            "Öğün eklenemedi: kullanıcı bulunamadı veya kısıt ihlali.")


def delete_meal(meal_id):
    execute("DELETE FROM meals WHERE meal_id = ?", (meal_id,))


# ------------------------------------------------------------------- Dashboard
def summary_counts():
    q = {
        "users": "SELECT COUNT(*) AS n FROM users",
        "programs": "SELECT COUNT(*) AS n FROM workout_programs",
        "sessions": "SELECT COUNT(*) AS n FROM activity_details",
        "meals": "SELECT COUNT(*) AS n FROM meals",
        "kcal": "SELECT SUM(calories) AS n FROM meals",
    }
    out = {}
    for k, sql in q.items():
        v = query(sql).iloc[0, 0]
        out[k] = 0 if pd.isna(v) else int(v)
    return out


def report_schedule():
    """Program + sıralı aktivite takvimi (4 tablo, iç içe INNER JOIN)."""
    return query(
        "SELECT u.first_name, u.last_name, wp.program_name, wp.start_date, wp.end_date, "
        "pa.order_no, a.activity_name "
        "FROM ((users AS u INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id) "
        "INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id) "
        "INNER JOIN activities AS a ON pa.activity_id = a.activity_id "
        "ORDER BY u.last_name, wp.program_id, pa.order_no")


def report_user_summary(start, end):
    """Kullanıcı egzersiz özeti (tarih aralığı)."""
    end_dt = datetime.combine(end, time(23, 59, 59))
    return query(
        "SELECT u.user_id, u.first_name, u.last_name, "
        "COUNT(ad.activity_detail_id) AS seans_sayisi, "
        "SUM(ad.duration_minutes) AS toplam_sure, "
        "AVG(ad.intensity_rpe) AS ort_rpe, MAX(ad.heart_rate) AS max_nabiz "
        "FROM (users AS u INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id) "
        "INNER JOIN activity_details AS ad ON wp.program_id = ad.program_id "
        "WHERE ad.activity_date >= ? AND ad.activity_date <= ? "
        "GROUP BY u.user_id, u.first_name, u.last_name "
        "ORDER BY u.last_name", (_dt(start), end_dt))


def report_daily_calories(min_kcal=1000):
    """Günlük toplam kalorisi >= eşik olanlar (GROUP BY + HAVING)."""
    return query(
        "SELECT u.user_id, u.first_name, u.last_name, m.meal_date AS gun, "
        "SUM(m.calories) AS toplam_kcal "
        "FROM users AS u INNER JOIN meals AS m ON u.user_id = m.user_id "
        "GROUP BY u.user_id, u.first_name, u.last_name, m.meal_date "
        "HAVING SUM(m.calories) >= ? "
        "ORDER BY m.meal_date DESC", (min_kcal,))


def report_pending_steps():
    """Henüz gerçekleştirilmemiş program adımları (5 tablo, LEFT JOIN + IS NULL)."""
    return query(
        "SELECT u.first_name, u.last_name, wp.program_name, pa.order_no, a.activity_name "
        "FROM (((users AS u INNER JOIN workout_programs AS wp ON u.user_id = wp.user_id) "
        "INNER JOIN program_activities AS pa ON wp.program_id = pa.program_id) "
        "INNER JOIN activities AS a ON pa.activity_id = a.activity_id) "
        "LEFT JOIN activity_details AS ad "
        "ON (pa.program_id = ad.program_id) AND (pa.order_no = ad.order_no) "
        "WHERE ad.activity_detail_id IS NULL "
        "ORDER BY u.last_name, wp.program_id, pa.order_no")